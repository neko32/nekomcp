"""Tests for Nominatim geocoding client."""

import httpx
import pytest
import respx

from nekomcp_weather.constants import USER_AGENT
from nekomcp_weather.nominatim import NOMINATIM_SEARCH_URL, NominatimGeocoder


@pytest.mark.asyncio
@respx.mock
async def test_resolve_success() -> None:
    respx.get(NOMINATIM_SEARCH_URL).mock(
        return_value=httpx.Response(200, json=[{"lat": "52.52", "lon": "13.41"}]),
    )
    async with httpx.AsyncClient() as client:
        geo = NominatimGeocoder(client, USER_AGENT)
        r = await geo.resolve("Berlin")
    assert r == (52.52, 13.41)


@pytest.mark.asyncio
@respx.mock
async def test_resolve_empty() -> None:
    respx.get(NOMINATIM_SEARCH_URL).mock(return_value=httpx.Response(200, json=[]))
    async with httpx.AsyncClient() as client:
        geo = NominatimGeocoder(client, USER_AGENT)
        assert await geo.resolve("Nowhere") is None


@pytest.mark.asyncio
@respx.mock
async def test_resolve_invalid_numbers() -> None:
    respx.get(NOMINATIM_SEARCH_URL).mock(
        return_value=httpx.Response(200, json=[{"lat": "nope", "lon": "1"}]),
    )
    async with httpx.AsyncClient() as client:
        geo = NominatimGeocoder(client, USER_AGENT)
        assert await geo.resolve("X") is None


@pytest.mark.asyncio
@respx.mock
async def test_resolve_malformed_json_type() -> None:
    respx.get(NOMINATIM_SEARCH_URL).mock(return_value=httpx.Response(200, json={"not": "list"}))
    async with httpx.AsyncClient() as client:
        geo = NominatimGeocoder(client, USER_AGENT)
        assert await geo.resolve("X") is None


@pytest.mark.asyncio
@respx.mock
async def test_resolve_first_not_dict() -> None:
    respx.get(NOMINATIM_SEARCH_URL).mock(return_value=httpx.Response(200, json=[123]))
    async with httpx.AsyncClient() as client:
        geo = NominatimGeocoder(client, USER_AGENT)
        assert await geo.resolve("X") is None


@pytest.mark.asyncio
@respx.mock
async def test_resolve_missing_lon() -> None:
    respx.get(NOMINATIM_SEARCH_URL).mock(
        return_value=httpx.Response(200, json=[{"lat": "1.0"}]),
    )
    async with httpx.AsyncClient() as client:
        geo = NominatimGeocoder(client, USER_AGENT)
        assert await geo.resolve("X") is None
