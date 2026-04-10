"""Human-readable formatting for MCP tool output."""

from nekomcp_weather.models import HourlyForecast

DEFAULT_MAX_HOURS = 24


def _fmt_optional_float(value: float | None) -> str:
    if value is None:
        return "-"
    return f"{value:.1f}"


def _fmt_optional_int(value: int | None) -> str:
    if value is None:
        return "-"
    return str(value)


def format_hourly_report(
    place: str,
    latitude: float,
    longitude: float,
    forecast: HourlyForecast,
    *,
    max_hours: int = DEFAULT_MAX_HOURS,
) -> str:
    """Build a compact text report (first ``max_hours`` hourly rows)."""
    lines: list[str] = [
        f"場所: {place}",
        f"座標: {latitude:.4f}, {longitude:.4f}",
        "",
        "時刻 (ローカル) | 気温(°C) | 湿度(%) | 降水確率(%)",
        "-" * 52,
    ]

    n = min(len(forecast.times_iso), max_hours)
    if n == 0:
        lines.append("予報データがありません。")
        return "\n".join(lines)

    for i in range(n):
        t = forecast.times_iso[i]
        temp = forecast.temperature_c[i] if i < len(forecast.temperature_c) else None
        rh = forecast.relative_humidity_pct[i] if i < len(forecast.relative_humidity_pct) else None
        pop = (
            forecast.precipitation_probability_pct[i]
            if i < len(forecast.precipitation_probability_pct)
            else None
        )
        row = (
            f"{t} | {_fmt_optional_float(temp)} | {_fmt_optional_int(rh)} | "
            f"{_fmt_optional_int(pop)}"
        )
        lines.append(row)

    return "\n".join(lines)


def format_current_report(
    place: str,
    latitude: float,
    longitude: float,
    current_time_iso: str,
    temperature_c: float | None,
    relative_humidity_pct: int | None,
    precipitation_probability_pct: int | None,
) -> str:
    """Build a compact text report for a single 'current' weather point."""
    lines = [
        f"場所: {place}",
        f"座標: {latitude:.4f}, {longitude:.4f}",
        f"基準時刻: {current_time_iso}",
        "",
        "現在に最も近い天気",
        f"気温(°C): {_fmt_optional_float(temperature_c)}",
        f"湿度(%): {_fmt_optional_int(relative_humidity_pct)}",
        f"降水確率(%): {_fmt_optional_int(precipitation_probability_pct)}",
    ]
    return "\n".join(lines)
