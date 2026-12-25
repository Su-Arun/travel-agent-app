"""Search rules (design section 7). Code decides the order, not the AI."""
import asyncio
from datetime import date, timedelta

LIMIT = 5
NEARBY_RADIUS_M = 8047  # 5 miles, about 8 km


def validate(check_in: date, check_out: date, guests: int, bedrooms: int, today: date) -> None:
    if not today < check_in <= today + timedelta(days=365):
        raise ValueError("check_in")
    # Any length of stay; the upper bound only stops absurd queries.
    if not 1 <= (check_out - check_in).days <= 365:
        raise ValueError("check_out")
    if not 1 <= guests <= 20:
        raise ValueError("guests")
    if not 0 <= bedrooms <= 10:
        raise ValueError("bedrooms")


def _cheapest_per_hotel(options: list[dict]) -> list[dict]:
    best: dict[str, dict] = {}
    for o in sorted(options, key=lambda o: o["total_minor"]):
        best.setdefault(o["hotel_id"], o)
    return list(best.values())


async def search_stays(inventory, places, *, check_in: date, check_out: date, guests: int,
                       bedrooms: int, today: date, lockoff: bool | None = None,
                       city: str | None = None, city_id: str | None = None,
                       max_price_minor: int | None = None) -> dict:
    """`inventory` and `places` are async (tool, args) -> dict callables."""
    validate(check_in, check_out, guests, bedrooms, today)
    result = {"outcome": "nothing_found", "city": None, "city_choices": [], "matches": [],
              "above_budget": [], "nearby": [], "other_dates": [],
              "places": {"status": "not_needed", "items": []}}

    cities = (await inventory("find_city", {"query": city or "", "city_id": city_id}))["cities"]
    if len(cities) > 1:
        return result | {"outcome": "choose_city", "city_choices": cities}
    found = cities[0] if cities else None
    result["city"] = found

    stay = {"guests": guests, "bedrooms": bedrooms, "lockoff": lockoff}

    async def options(cid: str, start: date, end: date) -> list[dict]:
        data = await inventory("get_room_options", stay | {
            "city_id": cid, "check_in": start.isoformat(), "check_out": end.isoformat()})
        return _cheapest_per_hotel(data["options"])

    # shortcut: budget is compared in the hotel's own currency; add exchange rates before
    # inventory spans more than one currency.
    def affordable(o: dict) -> bool:
        return max_price_minor is None or o["average_nightly_minor"] <= max_price_minor

    here = await options(found["city_id"], check_in, check_out) if found else []
    matches = [o for o in here if affordable(o)][:LIMIT]
    if matches:
        return result | {"outcome": "matches", "matches": matches}
    result["above_budget"] = here[:3]

    async def nearby() -> list[dict]:
        data = await inventory("get_nearby_room_options", stay | {
            "city_id": found["city_id"], "check_in": check_in.isoformat(),
            "check_out": check_out.isoformat(), "radius_m": NEARBY_RADIUS_M})
        hits = [o for o in _cheapest_per_hotel(data["options"]) if affordable(o)]
        return sorted(hits, key=lambda o: (o["distance_m"], o["total_minor"]))[:LIMIT]

    async def other_dates() -> list[dict]:
        shifts = [s for s in (1, -1, 2, -2, 3, -3) if check_in + timedelta(days=s) > today]
        windows = [(check_in + timedelta(days=s), check_out + timedelta(days=s)) for s in shifts]
        groups = await asyncio.gather(*(options(found["city_id"], a, b) for a, b in windows))
        seen: dict[str, dict] = {}
        for (start, end), group in zip(windows, groups):
            for o in group:
                if affordable(o):
                    seen.setdefault(o["hotel_id"],
                                    o | {"check_in": start.isoformat(), "check_out": end.isoformat()})
        return list(seen.values())[:LIMIT]

    async def recommendations() -> dict:
        try:
            data = await places("search_places", {
                "city_name": found["name"] if found else city or "",
                "latitude": found["latitude"] if found else None,
                "longitude": found["longitude"] if found else None,
                "limit": LIMIT})
        except Exception:  # a failed or slow Google must not fail the search
            return {"status": "unavailable", "items": []}
        return {"status": "shown" if data["places"] else "none", "items": data["places"]}

    async def nothing() -> list[dict]:
        return []

    result["nearby"], result["other_dates"], result["places"] = await asyncio.gather(
        nearby() if found else nothing(), other_dates() if found else nothing(), recommendations())

    if result["above_budget"]:
        result["outcome"] = "above_budget"
    elif result["nearby"] or result["other_dates"] or result["places"]["items"]:
        result["outcome"] = "alternatives"
    return result
