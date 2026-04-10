"""Orchestrates geocoding and forecast retrieval."""

from datetime import datetime

from nekomcp_weather.formatting import format_current_report, format_hourly_report
from nekomcp_weather.models import HourlyForecast
from nekomcp_weather.protocols import Geocoder, HourlyForecastProvider


class WeatherReportService:
    """Combine Nominatim + Open-Meteo into a single report string."""

    def __init__(self, geocoder: Geocoder, forecast: HourlyForecastProvider) -> None:
        self._geocoder = geocoder
        self._forecast = forecast

    async def build_report(self, place: str) -> str:
        coords = await self._geocoder.resolve(place)
        if coords is None:
            return f"地名「{place}」の位置を特定できませんでした。"
        lat, lon = coords
        data = await self._forecast.fetch_hourly(lat, lon)
        return format_hourly_report(place, lat, lon, data)

    async def build_current_report(self, place: str, now: datetime) -> str:
        coords = await self._geocoder.resolve(place)
        if coords is None:
            return f"地名「{place}」の位置を特定できませんでした。"
        lat, lon = coords
        data = await self._forecast.fetch_hourly(lat, lon)
        time_iso, temp, rh, pop = _pick_current_values(data, now)
        return format_current_report(place, lat, lon, time_iso, temp, rh, pop)


def _avg_float(a: float | None, b: float | None) -> float | None:
    if a is None and b is None:
        return None
    if a is None:
        return b
    if b is None:
        return a
    return (a + b) / 2


def _avg_int(a: int | None, b: int | None) -> int | None:
    if a is None and b is None:
        return None
    if a is None:
        return b
    if b is None:
        return a
    return int(round((a + b) / 2))


def _pick_current_values(
    forecast: HourlyForecast,
    now: datetime,
) -> tuple[str, float | None, int | None, int | None]:
    if not forecast.times_iso:
        return now.strftime("%Y-%m-%dT%H:%M"), None, None, None

    hour_prefix = now.strftime("%Y-%m-%dT%H:")
    idx = next((i for i, t in enumerate(forecast.times_iso) if t.startswith(hour_prefix)), 0)

    temp_now = forecast.temperature_c[idx] if idx < len(forecast.temperature_c) else None
    rh_now = (
        forecast.relative_humidity_pct[idx]
        if idx < len(forecast.relative_humidity_pct)
        else None
    )
    pop_now = (
        forecast.precipitation_probability_pct[idx]
        if idx < len(forecast.precipitation_probability_pct)
        else None
    )

    if now.hour == 23 or now.minute == 0 or idx + 1 >= len(forecast.times_iso):
        return forecast.times_iso[idx], temp_now, rh_now, pop_now

    temp_next = forecast.temperature_c[idx + 1] if idx + 1 < len(forecast.temperature_c) else None
    rh_next = (
        forecast.relative_humidity_pct[idx + 1]
        if idx + 1 < len(forecast.relative_humidity_pct)
        else None
    )
    pop_next = (
        forecast.precipitation_probability_pct[idx + 1]
        if idx + 1 < len(forecast.precipitation_probability_pct)
        else None
    )
    return (
        f"{forecast.times_iso[idx]} ~ {forecast.times_iso[idx + 1]} の平均",
        _avg_float(temp_now, temp_next),
        _avg_int(rh_now, rh_next),
        _avg_int(pop_now, pop_next),
    )
