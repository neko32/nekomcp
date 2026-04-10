"""Validated user inputs for weather tools."""

MAX_PLACE_NAME_LEN = 200


def validate_place_name(raw: str) -> str:
    """Return a stripped place name or raise ValueError."""
    s = raw.strip()
    if not s:
        msg = "場所が空です。"
        raise ValueError(msg)
    if len(s) > MAX_PLACE_NAME_LEN:
        msg = "場所名が長すぎます。"
        raise ValueError(msg)
    return s
