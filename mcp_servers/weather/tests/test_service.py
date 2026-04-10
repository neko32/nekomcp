"""Tests for WeatherReportService with fake backends."""

from datetime import datetime

import pytest

from nekomcp_weather.models import HourlyForecast
from nekomcp_weather.service import WeatherReportService, _pick_current_values


class FakeGeocoder:
    def __init__(self, result: tuple[float, float] | None) -> None:
        self._result = result
        self.calls: list[str] = []

    async def resolve(self, place: str) -> tuple[float, float] | None:
        self.calls.append(place)
        return self._result


class FakeForecast:
    def __init__(self, data: HourlyForecast) -> None:
        self._data = data
        self.coords: list[tuple[float, float]] = []

    async def fetch_hourly(self, latitude: float, longitude: float) -> HourlyForecast:
        self.coords.append((latitude, longitude))
        return self._data


@pytest.mark.asyncio
async def test_build_report_not_found() -> None:
    svc = WeatherReportService(FakeGeocoder(None), FakeForecast(HourlyForecast((), (), (), ())))
    out = await svc.build_report("Nowhere")
    assert "特定できません" in out


@pytest.mark.asyncio
async def test_build_report_ok() -> None:
    fc = HourlyForecast(("2025-01-01T00:00",), (3.0,), (40,), (5,))
    geo = FakeGeocoder((1.0, 2.0))
    fore = FakeForecast(fc)
    svc = WeatherReportService(geo, fore)
    out = await svc.build_report("Somewhere")
    assert "Somewhere" in out
    assert fore.coords == [(1.0, 2.0)]
    assert "3.0" in out or "3" in out


def test_pick_current_values_average_between_hours() -> None:
    fc = HourlyForecast(
        ("2025-01-01T13:00", "2025-01-01T14:00", "2025-01-01T15:00"),
        (10.0, 12.0, 14.0),
        (60, 70, 80),
        (20, 40, 60),
    )
    now = datetime(2025, 1, 1, 13, 36)
    t, temp, rh, pop = _pick_current_values(fc, now)
    assert "13:00" in t and "14:00" in t
    assert temp == 11.0
    assert rh == 65
    assert pop == 30


def test_pick_current_values_23_hour_uses_only_23() -> None:
    fc = HourlyForecast(
        ("2025-01-01T23:00", "2025-01-02T00:00"),
        (5.0, 50.0),
        (44, 99),
        (10, 90),
    )
    now = datetime(2025, 1, 1, 23, 35)
    t, temp, rh, pop = _pick_current_values(fc, now)
    assert t == "2025-01-01T23:00"
    assert temp == 5.0
    assert rh == 44
    assert pop == 10
