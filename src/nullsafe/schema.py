"""Schema loading and output validation.

The task contract is deliberately tiny: a fixed set of keys, each either
``null`` (clause absent) or ``{"text": "<verbatim span>"}``.
"""
from __future__ import annotations

import json
from pathlib import Path

DEFAULT_SCHEMA_PATH = Path(__file__).resolve().parents[2] / "schema" / "contract_clauses.json"


def load_schema(path: str | Path | None = None) -> dict:
    p = Path(path) if path else DEFAULT_SCHEMA_PATH
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def field_names(schema: dict) -> list[str]:
    return list(schema["fields"].keys())


def validate_output(obj, schema: dict) -> tuple[bool, list[str]]:
    """Return (ok, errors). ``obj`` is the parsed JSON object, not a string."""
    errors: list[str] = []
    if not isinstance(obj, dict):
        return False, ["output is not a JSON object"]

    expected = set(schema["fields"])
    have = set(obj)
    missing = expected - have
    extra = have - expected
    if missing:
        errors.append(f"missing keys: {sorted(missing)}")
    if extra:
        errors.append(f"unexpected keys: {sorted(extra)}")

    for key in sorted(expected & have):
        value = obj[key]
        if value is None:
            continue
        if not isinstance(value, dict):
            errors.append(f"{key}: must be null or an object")
            continue
        if set(value) != {"text"}:
            errors.append(f"{key}: object must have exactly one key 'text'")
            continue
        text = value.get("text")
        if not isinstance(text, str) or not text.strip():
            errors.append(f"{key}: 'text' must be a non-empty string")

    return not errors, errors
