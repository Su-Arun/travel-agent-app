import asyncio
from datetime import date

import pytest

from app.search import NEARBY_RADIUS_M, search_stays, validate

TODAY = date(2027, 1, 1)
IN, OUT = date(2027, 3, 12), date(2027, 3, 15)
ORLANDO = {"city_id": "orl", "name": "Orlando", "country": "US", "latitude": 28.5, "longitude": -81.4}


def option(name, nightly, **extra):
    return {"hotel_id": name, "hotel_name": name, "average_nightly_minor": nightly,
            "total_minor": nightly * 3} | extra


async def inventory(tool, args):
    assert tool == "find_city" or args["bedrooms"] == 2 and args["lockoff"] is False
    if tool == "find_city":
        return {"cities": [ORLANDO]}
    if tool == "get_nearby_room_options":
        assert args["radius_m"] == NEARBY_RADIUS_M
        return {"options": [option("Far Villas", 9000, city="Kissimmee", distance_m=6000),
                            option("Near Villas", 9900, city="Kissimmee", distance_m=2000),
                            option("Dear Villas", 50000, city="Kissimmee", distance_m=1000)]}
    free = args["check_in"] == "2027-03-15"
    return {"options": [option("Orlando Resort", 8000)] if free else []}


async def places(tool, args):
    return {"places": [{"name": "A"}, {"name": "B"}]}


async def broken_places(tool, args):
    raise TimeoutError


def run(places_fn=places, inventory_fn=inventory):
    return asyncio.run(search_stays(
        inventory_fn, places_fn, city="Orlando", check_in=IN, check_out=OUT, guests=4,
        bedrooms=2, lockoff=False, max_price_minor=12000, today=TODAY))


def test_full_city_recommends_hotels_within_five_miles_nearest_first():
    body = run()
    assert NEARBY_RADIUS_M == 8047
    assert body["outcome"] == "alternatives"
    assert [o["hotel_name"] for o in body["nearby"]] == ["Near Villas", "Far Villas"]
    assert body["other_dates"][0]["check_in"] == "2027-03-15"


def test_google_failure_keeps_our_results():
    body = run(broken_places)
    assert body["places"]["status"] == "unavailable"
    assert body["nearby"]


def test_google_is_not_called_when_we_have_a_match():
    async def available(tool, args):
        if tool == "find_city":
            return {"cities": [ORLANDO]}
        return {"options": [option("Orlando Resort", 8000)]}

    body = run(broken_places, available)
    assert body["outcome"] == "matches"
    assert body["places"]["status"] == "not_needed"


def test_a_stay_can_be_longer_than_thirty_nights():
    validate(IN, date(2027, 6, 1), guests=2, bedrooms=0, today=TODAY)


@pytest.mark.parametrize("bedrooms", [-1, 11])
def test_bedrooms_out_of_range(bedrooms):
    with pytest.raises(ValueError):
        validate(IN, OUT, guests=2, bedrooms=bedrooms, today=TODAY)
