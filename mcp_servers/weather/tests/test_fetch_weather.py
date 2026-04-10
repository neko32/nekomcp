"""Tests for fetch_weather_for_place (HTTP integration with mocks)."""

from datetime import datetime

import httpx
import pytest
import respx

from nekomcp_weather import weather as weather_mod
from nekomcp_weather.nominatim import NOMINATIM_SEARCH_URL
from nekomcp_weather.open_meteo import OPEN_METEO_FORECAST_URL
from nekomcp_weather.weather import fetch_weather_for_place, fetch_weather_now_for_place


@pytest.mark.asyncio
@respx.mock
async def test_fetch_weather_happy_path() -> None:
    respx.get(NOMINATIM_SEARCH_URL).mock(
        return_value=httpx.Response(200, json=[{"lat": "1", "lon": "2"}]),
    )
    respx.get(OPEN_METEO_FORECAST_URL).mock(
        return_value=httpx.Response(
            200,
            json={
                "hourly": {
                    "time": ["2025-01-01T00:00"],
                    "temperature_2m": [0.0],
                    "relative_humidity_2m": [55],
                    "precipitation_probability": [7],
                },
            },
        ),
    )
    out = await fetch_weather_for_place("Somewhere")
    assert "Somewhere" in out
    assert "1.0000" in out
    assert "2.0000" in out


@pytest.mark.asyncio
@respx.mock
async def test_fetch_weather_validation_error() -> None:
    out = await fetch_weather_for_place("   ")
    assert "空" in out


@pytest.mark.asyncio
@respx.mock
async def test_fetch_weather_http_error() -> None:
    respx.get(NOMINATIM_SEARCH_URL).mock(return_value=httpx.Response(500))
    out = await fetch_weather_for_place("Tokyo")
    assert "失敗" in out


@pytest.mark.asyncio
@respx.mock
async def test_get_weather_tool_calls_chain() -> None:
    from nekomcp_weather.weather import get_weather

    respx.get(NOMINATIM_SEARCH_URL).mock(
        return_value=httpx.Response(200, json=[{"lat": "1", "lon": "2"}]),
    )
    respx.get(OPEN_METEO_FORECAST_URL).mock(
        return_value=httpx.Response(
            200,
            json={
                "hourly": {
                    "time": ["2025-01-01T00:00"],
                    "temperature_2m": [0.0],
                    "relative_humidity_2m": [55],
                    "precipitation_probability": [7],
                },
            },
        ),
    )
    out = await get_weather("Somewhere")
    assert "Somewhere" in out


@pytest.mark.asyncio
@respx.mock
async def test_fetch_geocode_miss_message() -> None:
    respx.get(NOMINATIM_SEARCH_URL).mock(return_value=httpx.Response(200, json=[]))
    out = await fetch_weather_for_place("NowhereLand")
    assert "特定できません" in out


@pytest.mark.asyncio
@respx.mock
async def test_fetch_weather_now_averages_13_and_14(monkeypatch: pytest.MonkeyPatch) -> None:
    class FixedDatetime(datetime):
        @classmethod
        def now(cls, tz=None):  # type: ignore[override]
            return cls(2025, 1, 1, 13, 36)

    monkeypatch.setattr(weather_mod, "datetime", FixedDatetime)

    respx.get(NOMINATIM_SEARCH_URL).mock(
        return_value=httpx.Response(200, json=[{"lat": "1", "lon": "2"}]),
    )
    respx.get(OPEN_METEO_FORECAST_URL).mock(
        return_value=httpx.Response(
            200,
            json={
                "hourly": {
                    "time": ["2025-01-01T13:00", "2025-01-01T14:00"],
                    "temperature_2m": [10.0, 14.0],
                    "relative_humidity_2m": [50, 70],
                    "precipitation_probability": [20, 40],
                },
            },
        ),
    )
    out = await fetch_weather_now_for_place("Sano")
    assert "平均" in out
    assert "12.0" in out
    assert "60" in out
    assert "30" in out


@pytest.mark.asyncio
@respx.mock
async def test_fetch_weather_now_23_uses_only_23(monkeypatch: pytest.MonkeyPatch) -> None:
    class FixedDatetime(datetime):
        @classmethod
        def now(cls, tz=None):  # type: ignore[override]
            return cls(2025, 1, 1, 23, 35)

    monkeypatch.setattr(weather_mod, "datetime", FixedDatetime)

    respx.get(NOMINATIM_SEARCH_URL).mock(
        return_value=httpx.Response(200, json=[{"lat": "1", "lon": "2"}]),
    )
    respx.get(OPEN_METEO_FORECAST_URL).mock(
        return_value=httpx.Response(
            200,
            json={
                "hourly": {
                    "time": ["2025-01-01T23:00", "2025-01-02T00:00"],
                    "temperature_2m": [5.0, 50.0],
                    "relative_humidity_2m": [44, 99],
                    "precipitation_probability": [10, 90],
                },
            },
        ),
    )
    out = await fetch_weather_now_for_place("NYC")
    assert "23:00" in out
    assert "5.0" in out
    assert "44" in out
    assert "10" in out
