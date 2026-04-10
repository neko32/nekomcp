"""Domain models for forecast data."""

from dataclasses import dataclass


@dataclass(frozen=True)
class HourlyForecast:
    """Open-Meteo hourly series used for MCP output."""

    times_iso: tuple[str, ...]
    temperature_c: tuple[float | None, ...]
    relative_humidity_pct: tuple[int | None, ...]
    precipitation_probability_pct: tuple[int | None, ...]
