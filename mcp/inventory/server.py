"""inventory-mcp: read-only hotel inventory. No tool writes anything."""
import os
from datetime import date
from typing import Any

import psycopg
from psycopg.rows import dict_row

from mcp.server import MCPServer
from mcp.server.transport_security import TransportSecuritySettings

mcp = MCPServer("inventory")
CITY = "id::text AS city_id, name, region, country, latitude, longitude"


def run(sql: str, params: dict) -> list[dict]:
    with psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row) as conn:
        return conn.execute(sql, params).fetchall()


@mcp.tool()
def find_city(query: str = "", city_id: str | None = None) -> dict[str, Any]:
    """Find cities by id, else by exact name or alias, else by similar spelling."""
    if city_id:
        return {"cities": run(f"SELECT {CITY} FROM cities WHERE id::text = %(id)s", {"id": city_id})}
    params = {"q": query.strip().lower()}
    exact = run(f"""SELECT {CITY} FROM cities
                    WHERE lower(name) = %(q)s OR %(q)s = ANY(aliases) LIMIT 5""", params)
    return {"cities": exact or run(
        f"""SELECT {CITY} FROM cities WHERE similarity(lower(name), %(q)s) > 0.3
            ORDER BY similarity(lower(name), %(q)s) DESC LIMIT 5""", params)}


OPTION_COLUMNS = """h.id AS hotel_id, h.name AS hotel_name, h.website,
    rt.id AS room_type_id, rt.name AS room_name, rt.currency,
    SUM(rn.price_minor)::int AS total_minor,
    ROUND(AVG(rn.price_minor))::int AS average_nightly_minor,
    to_char(MIN(rn.updated_at) AT TIME ZONE 'UTC',
            'YYYY-MM-DD"T"HH24:MI"Z"') AS availability_as_of"""
# A stay matches only when every one of its nights is available.
STAY_JOIN = """JOIN room_types rt ON rt.hotel_id = h.id
    JOIN room_nights rn ON rn.room_type_id = rt.id"""
STAY_FILTER = """rt.capacity >= %(guests)s AND rt.bedrooms = %(bedrooms)s
    AND (%(lockoff)s::boolean IS NULL OR rt.is_lockoff = %(lockoff)s::boolean)
    AND rn.night >= %(in)s AND rn.night < %(out)s AND rn.is_available"""


def stay_params(city_id, check_in, check_out, guests, bedrooms, lockoff) -> dict:
    return {"city": city_id, "in": check_in, "out": check_out, "guests": guests,
            "bedrooms": bedrooms, "lockoff": lockoff, "nights": (check_out - check_in).days}


@mcp.tool()
def get_room_options(city_id: str, check_in: date, check_out: date, guests: int,
                     bedrooms: int, lockoff: bool | None = None) -> dict[str, Any]:
    """Units in this city that are available on every night of the stay."""
    return {"options": run(
        f"""SELECT {OPTION_COLUMNS} FROM hotels h {STAY_JOIN}
            WHERE h.city_id = %(city)s AND {STAY_FILTER}
            GROUP BY h.id, rt.id
            HAVING COUNT(*) = %(nights)s""",
        stay_params(city_id, check_in, check_out, guests, bedrooms, lockoff))}


@mcp.tool()
def get_nearby_room_options(city_id: str, check_in: date, check_out: date, guests: int,
                            bedrooms: int, radius_m: int,
                            lockoff: bool | None = None) -> dict[str, Any]:
    """Available units outside this city, within radius_m metres of any of its hotels."""
    params = stay_params(city_id, check_in, check_out, guests, bedrooms, lockoff)
    # Measured from the city's hotels, or from the city centre when it has none.
    # shortcut: compares every hotel; add an earthdistance GiST index for a large inventory.
    return {"options": run(
        f"""WITH origin AS (
              SELECT latitude, longitude FROM hotels WHERE city_id = %(city)s
              UNION ALL
              SELECT latitude, longitude FROM cities WHERE id = %(city)s
                AND NOT EXISTS (SELECT 1 FROM hotels WHERE city_id = %(city)s)),
            near AS (
              SELECT h.id, MIN(earth_distance(ll_to_earth(h.latitude, h.longitude),
                                              ll_to_earth(o.latitude, o.longitude))) AS metres
              FROM hotels h CROSS JOIN origin o
              WHERE h.city_id <> %(city)s
              GROUP BY h.id)
            SELECT {OPTION_COLUMNS}, c.name AS city, ROUND(near.metres)::int AS distance_m
            FROM near JOIN hotels h ON h.id = near.id JOIN cities c ON c.id = h.city_id
            {STAY_JOIN}
            WHERE near.metres <= %(radius)s AND {STAY_FILTER}
            GROUP BY h.id, rt.id, c.name, near.metres
            HAVING COUNT(*) = %(nights)s""",
        params | {"radius": radius_m})}


@mcp.tool()
def get_hotel(hotel_id: str) -> dict[str, Any]:
    """Details of one hotel."""
    rows = run("""SELECT id::text AS hotel_id, name, description, amenities, website
                    FROM hotels WHERE id::text = %(id)s""", {"id": hotel_id})
    return {"hotel": rows[0] if rows else None}


if __name__ == "__main__":
    mcp.run(transport="streamable-http", host="0.0.0.0", port=int(os.environ.get("PORT", "8000")),
            stateless_http=True, transport_security=TransportSecuritySettings(
                allowed_hosts=os.environ.get("MCP_ALLOWED_HOSTS", "localhost:*").split(",")))
