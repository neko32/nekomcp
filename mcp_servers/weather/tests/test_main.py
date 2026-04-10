"""Tests for CLI entrypoint."""

import pytest

from nekomcp_weather import weather as weather_mod


def test_main_calls_mcp_run(monkeypatch: pytest.MonkeyPatch) -> None:
    called: dict[str, bool] = {}

    def fake_run() -> None:
        called["ok"] = True

    monkeypatch.setattr(weather_mod.mcp, "run", fake_run)
    weather_mod.main()
    assert called.get("ok") is True
