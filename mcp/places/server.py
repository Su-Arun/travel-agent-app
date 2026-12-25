"""places-mcp: Google Places recommendations. Keeps nothing."""
import os
from typing import Any

import httpx

from mcp.server import MCPServer
from mcp.server.transport_security import TransportSecuritySettings

mcp = MCPServer("places")


@mcp.tool()
async def search_places(city_name: str, latitude: float | None = None,
                        longitude: float | None = None, limit: int = 5) -> dict[str, Any]:
    """Lodgings in a city, from Google Places."""
    key = os.environ.get("GOOGLE_PLACES_API_KEY")
    if not key:
        return {"places": []}
    body: dict[str, Any] = {"textQuery": f"hotels in {city_name[:80]}", "includedType": "lodging",
                            "pageSize": max(1, min(limit, 5))}
    if latitude is not None and longitude is not None:
        body["locationBias"] = {"circle": {
            "center": {"latitude": latitude, "longitude": longitude}, "radius": 20000}}
    async with httpx.AsyncClient(timeout=1.8) as client:
        response = await client.post(
            "https://places.googleapis.com/v1/places:searchText", json=body,
            headers={"X-Goog-Api-Key": key, "X-Goog-FieldMask":
                     "places.id,places.displayName,places.rating,places.googleMapsUri"})
    response.raise_for_status()
    return {"places": [{"place_id": p["id"], "name": p["displayName"]["text"],
                        "rating": p.get("rating"), "maps_url": p.get("googleMapsUri")}
                       for p in response.json().get("places", [])]}


if __name__ == "__main__":
    mcp.run(transport="streamable-http", host="0.0.0.0", port=int(os.environ.get("PORT", "8000")),
            stateless_http=True, transport_security=TransportSecuritySettings(
                allowed_hosts=os.environ.get("MCP_ALLOWED_HOSTS", "localhost:*").split(",")))
