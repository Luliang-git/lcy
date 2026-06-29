from __future__ import annotations

from typing import Any


def sanitize_text(value: str) -> str:
    if not value:
        return value
    if not any(0xD800 <= ord(ch) <= 0xDFFF for ch in value):
        return value
    return "".join("\uFFFD" if 0xD800 <= ord(ch) <= 0xDFFF else ch for ch in value)


def sanitize_jsonish(value: Any) -> Any:
    if isinstance(value, str):
        return sanitize_text(value)
    if isinstance(value, list):
        return [sanitize_jsonish(item) for item in value]
    if isinstance(value, tuple):
        return [sanitize_jsonish(item) for item in value]
    if isinstance(value, dict):
        return {key: sanitize_jsonish(item) for key, item in value.items()}
    return value
