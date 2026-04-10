"""Tests for forecast text formatting."""

from nekomcp_weather.formatting import format_hourly_report
from nekomcp_weather.models import HourlyForecast


def test_format_empty_forecast() -> None:
    out = format_hourly_report("X", 0.0, 0.0, HourlyForecast((), (), (), ()))
    assert "予報データがありません" in out
    assert "場所: X" in out


def test_format_rows() -> None:
    fc = HourlyForecast(
        ("2025-01-01T00:00", "2025-01-01T01:00"),
        (1.2, None),
        (50, None),
        (10, 20),
    )
    out = format_hourly_report("Berlin", 52.5, 13.4, fc, max_hours=2)
    assert "Berlin" in out
    assert "52.5000" in out
    assert "2025-01-01T00:00" in out
    assert "1.2" in out
    assert "-" in out
