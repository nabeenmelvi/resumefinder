"""
utils/helpers.py
Small shared utilities used across modules.
"""

import json


def to_json(value) -> str:
    return json.dumps(value if value is not None else [])


def from_json(value, default=None):
    if not value:
        return default if default is not None else []
    try:
        return json.loads(value)
    except (json.JSONDecodeError, TypeError):
        return default if default is not None else []


def score_color(score: float) -> str:
    """Returns a hex color for a 0-100 score, used in dashboard badges."""
    if score >= 70:
        return "#2ecc71"  # green
    if score >= 50:
        return "#f39c12"  # amber
    return "#e74c3c"  # red


def truncate(text: str, length: int = 120) -> str:
    if text is None:
        return ""
    return text if len(text) <= length else text[: length - 1] + "…"
