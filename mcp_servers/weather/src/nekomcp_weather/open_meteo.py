"""Open-Meteo forecast client."""

from typing import Any

import httpx

from nekomcp_weather.models import HourlyForecast

OPEN_METEO_FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
HOURLY_PARAMS = "temperature_2m,relative_humidity_2m,precipitation_probability"


def _as_tuple_str_list(value: Any) -> tuple[str, ...]:
    if not isinstance(value, list):
        return ()
    out: list[str] = []
    for item in value:
        if isinstance(item, str):
            out.append(item)
    return tuple(out)


def _as_tuple_float_optional(value: Any) -> tuple[float | None, ...]:
    if not isinstance(value, list):
        return ()
    out: list[float | None] = []
    for item in value:
        if item is None or isinstance(item, bool):
            out.append(None)
        elif isinstance(item, int | float):
            out.append(float(item))
        else:
            out.append(None)
    return tuple(out)


def _as_tuple_int_optional(value: Any) -> tuple[int | None, ...]:
    if not isinstance(value, list):
        return ()
    out: list[int | None] = []
    for item in value:
        if item is None or isinstance(item, bool):
            out.append(None)
        elif isinstance(item, int | float):
            out.append(int(item))
        else:
            out.append(None)
    return tuple(out)


class OpenMeteoClient:
    """Fetch hourly forecast fields from Open-Meteo."""

    def __init__(self, client: httpx.AsyncClient) -> None:
        self._client = client

    async def fetch_hourly(self, latitude: float, longitude: float) -> HourlyForecast:
        params = {
            "latitude": latitude,
            "longitude": longitude,
            "hourly": HOURLY_PARAMS,
        }
        response = await self._client.get(OPEN_METEO_FORECAST_URL, params=params)
        response.raise_for_status()
        payload: Any = response.json()
        hourly = payload.get("hourly") if isinstance(payload, dict) else None
        if not isinstance(hourly, dict):
            return HourlyForecast((), (), (), ())

        times = _as_tuple_str_list(hourly.get("time"))
        temps = _as_tuple_float_optional(hourly.get("temperature_2m"))
        rh = _as_tuple_int_optional(hourly.get("relative_humidity_2m"))
        pop = _as_tuple_int_optional(hourly.get("precipitation_probability"))

        n = len(times)
        temps = temps[:n] if len(temps) >= n else temps + (None,) * (n - len(temps))
        rh = rh[:n] if len(rh) >= n else rh + (None,) * (n - len(rh))
        pop = pop[:n] if len(pop) >= n else pop + (None,) * (n - len(pop))

        return HourlyForecast(times, temps, rh, pop)
