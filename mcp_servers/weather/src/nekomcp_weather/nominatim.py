"""Nominatim geocoding client."""

from typing import Any

import httpx

NOMINATIM_SEARCH_URL = "https://nominatim.openstreetmap.org/search"


class NominatimGeocoder:
    """Resolve place names to coordinates using the public Nominatim API."""

    def __init__(self, client: httpx.AsyncClient, user_agent: str) -> None:
        self._client = client
        self._user_agent = user_agent

    async def resolve(self, place: str) -> tuple[float, float] | None:
        headers = {"User-Agent": self._user_agent}
        params: dict[str, str | int] = {
            "q": place,
            "format": "json",
            "limit": 1,
        }
        response = await self._client.get(NOMINATIM_SEARCH_URL, headers=headers, params=params)
        response.raise_for_status()
        data: Any = response.json()
        if not isinstance(data, list) or not data:
            return None
        first = data[0]
        if not isinstance(first, dict):
            return None
        lat_raw = first.get("lat")
        lon_raw = first.get("lon")
        if lat_raw is None or lon_raw is None:
            return None
        try:
            lat = float(lat_raw)
            lon = float(lon_raw)
        except (TypeError, ValueError):
            return None
        return (lat, lon)
