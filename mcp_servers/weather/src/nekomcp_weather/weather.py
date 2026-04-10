"""FastMCP entrypoint for the Weather server."""

from datetime import datetime

import httpx
from mcp.server.fastmcp import FastMCP

from nekomcp_weather.constants import USER_AGENT
from nekomcp_weather.nominatim import NominatimGeocoder
from nekomcp_weather.open_meteo import OpenMeteoClient
from nekomcp_weather.service import WeatherReportService
from nekomcp_weather.validation import validate_place_name

mcp = FastMCP("Weather")


async def fetch_weather_for_place(place_name: str) -> str:
    """Validate input, call Nominatim + Open-Meteo, and return a report string."""
    try:
        place = validate_place_name(place_name)
    except ValueError as exc:
        return str(exc)
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            geocoder = NominatimGeocoder(client, USER_AGENT)
            forecast_client = OpenMeteoClient(client)
            service = WeatherReportService(geocoder, forecast_client)
            return await service.build_report(place)
    except httpx.HTTPError:
        return "天気情報の取得に失敗しました。しばらくしてから再度お試しください。"


async def fetch_weather_now_for_place(place_name: str) -> str:
    """Return current-time-focused weather using local PC time."""
    try:
        place = validate_place_name(place_name)
    except ValueError as exc:
        return str(exc)
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            geocoder = NominatimGeocoder(client, USER_AGENT)
            forecast_client = OpenMeteoClient(client)
            service = WeatherReportService(geocoder, forecast_client)
            return await service.build_current_report(place, datetime.now())
    except httpx.HTTPError:
        return "天気情報の取得に失敗しました。しばらくしてから再度お試しください。"


@mcp.tool()
async def get_weather(place_name: str) -> str:
    """地名を指定し、気温・湿度・降水確率の時間別予報（先頭24時間）を返します。"""
    return await fetch_weather_for_place(place_name)


@mcp.tool()
async def get_weather_now(place_name: str) -> str:
    """地名を指定し、現在時刻に最も近い天気を返します。"""
    return await fetch_weather_now_for_place(place_name)


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()  # pragma: no cover
