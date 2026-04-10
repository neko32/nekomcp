"""Tests for place name validation."""

import pytest

from nekomcp_weather.validation import MAX_PLACE_NAME_LEN, validate_place_name


def test_validate_strips_and_ok() -> None:
    assert validate_place_name("  Tokyo  ") == "Tokyo"


def test_validate_empty_raises() -> None:
    with pytest.raises(ValueError, match="空"):
        validate_place_name("")
    with pytest.raises(ValueError, match="空"):
        validate_place_name("   ")


def test_validate_too_long_raises() -> None:
    s = "a" * (MAX_PLACE_NAME_LEN + 1)
    with pytest.raises(ValueError, match="長すぎ"):
        validate_place_name(s)
