"""Unit tests for Open-Meteo JSON parsing helpers."""

from nekomcp_weather.open_meteo import (
    _as_tuple_float_optional,
    _as_tuple_int_optional,
    _as_tuple_str_list,
)


def test_as_tuple_str_list_not_list() -> None:
    assert _as_tuple_str_list(None) == ()
    assert _as_tuple_str_list("x") == ()


def test_as_tuple_str_list_filters_non_strings() -> None:
    assert _as_tuple_str_list(["a", 1, "b"]) == ("a", "b")


def test_as_tuple_float_optional() -> None:
    assert _as_tuple_float_optional(None) == ()
    assert _as_tuple_float_optional([None, True, 1, 2.5, "bad"]) == (None, None, 1.0, 2.5, None)


def test_as_tuple_int_optional() -> None:
    assert _as_tuple_int_optional(None) == ()
    assert _as_tuple_int_optional([None, True, 3, 4.7]) == (None, None, 3, 4)
    assert _as_tuple_int_optional(["nope"]) == (None,)
