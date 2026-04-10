"""Protocols for external HTTP-backed services (geocoding, forecast)."""

from typing import Protocol

from nekomcp_weather.models import HourlyForecast


class Geocoder(Protocol):
    async def resolve(self, place: str) -> tuple[float, float] | None:
        """Return (latitude, longitude) in WGS84, or None if not found."""


class HourlyForecastProvider(Protocol):
    async def fetch_hourly(self, latitude: float, longitude: float) -> HourlyForecast:
        """Fetch hourly forecast for the given coordinates."""
