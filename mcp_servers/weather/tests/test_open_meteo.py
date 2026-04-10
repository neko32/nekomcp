"""Tests for Open-Meteo client."""

import httpx
import pytest
import respx

from nekomcp_weather.models import HourlyForecast
from nekomcp_weather.open_meteo import OPEN_METEO_FORECAST_URL, OpenMeteoClient


@pytest.mark.asyncio
@respx.mock
async def test_fetch_hourly_success() -> None:
    payload = {
        "hourly": {
            "time": ["2025-01-01T00:00"],
            "temperature_2m": [1.5],
            "relative_humidity_2m": [60],
            "precipitation_probability": [12],
        },
    }
    respx.get(OPEN_METEO_FORECAST_URL).mock(return_value=httpx.Response(200, json=payload))
    async with httpx.AsyncClient() as client:
        om = OpenMeteoClient(client)
        fc = await om.fetch_hourly(1.0, 2.0)
    assert isinstance(fc, HourlyForecast)
    assert fc.times_iso == ("2025-01-01T00:00",)
    assert fc.temperature_c == (1.5,)
    assert fc.relative_humidity_pct == (60,)
    assert fc.precipitation_probability_pct == (12,)


@pytest.mark.asyncio
@respx.mock
async def test_fetch_hourly_missing_hourly_key() -> None:
    respx.get(OPEN_METEO_FORECAST_URL).mock(return_value=httpx.Response(200, json={}))
    async with httpx.AsyncClient() as client:
        om = OpenMeteoClient(client)
        fc = await om.fetch_hourly(0.0, 0.0)
    assert fc == HourlyForecast((), (), (), ())


@pytest.mark.asyncio
@respx.mock
async def test_fetch_hourly_short_series_padded() -> None:
    payload = {
        "hourly": {
            "time": ["a", "b"],
            "temperature_2m": [1.0],
            "relative_humidity_2m": [],
            "precipitation_probability": [3, 4],
        },
    }
    respx.get(OPEN_METEO_FORECAST_URL).mock(return_value=httpx.Response(200, json=payload))
    async with httpx.AsyncClient() as client:
        om = OpenMeteoClient(client)
        fc = await om.fetch_hourly(0.0, 0.0)
    assert len(fc.times_iso) == 2
    assert fc.temperature_c[0] == 1.0
    assert fc.temperature_c[1] is None
