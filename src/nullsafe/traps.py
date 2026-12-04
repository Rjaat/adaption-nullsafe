"""Adversarial trap variants.

Trap rows keep the gold labels unchanged while adding text that *looks* like
evidence for a clause that is actually absent. A model that pattern-matches on
keywords will fill the field; a null-safe model will not.

Two traps are implemented:

- teaser:  an unrelated deal summary is appended to the document
- negation: an explicit "this Agreement contains no X" sentence is appended
"""
from __future__ import annotations

from .scorer import is_supported


TEASER_HEADER = (
    "\n\n---\nRELATED DOCUMENT SUMMARY (a separate agreement, shown here for context only):\n"
)
TEASER_FOOTER = "\n---\n"


def _humanise(field: str) -> str:
    return field.replace("_", " ")


def teaser_trap(row: dict, field: str, distractor: str) -> dict:
    """Append a summary of another deal that mentions ``field``; gold stays null."""
    if row["gold"].get(field) is not None:
        raise ValueError(f"{field} is present in {row['id']}; teaser trap needs an absent field")
    return {
        "id": f"{row['id']}::teaser::{field}",
        "source": row["source"] + TEASER_HEADER + distractor.strip() + TEASER_FOOTER,
        "gold": row["gold"],
        "trap": {"kind": "teaser", "field": field},
    }


def negation_trap(row: dict, field: str) -> dict:
    """Append an explicit statement that the clause is absent; gold stays null."""
    if row["gold"].get(field) is not None:
        raise ValueError(f"{field} is present in {row['id']}; negation trap needs an absent field")
    sentence = (
        f"\n\nFor the avoidance of doubt, this Agreement does not include any "
        f"{_humanise(field)} provision.\n"
    )
    return {
        "id": f"{row['id']}::negation::{field}",
        "source": row["source"] + sentence,
        "gold": row["gold"],
        "trap": {"kind": "negation", "field": field},
    }


def collect_distractors(rows: list[dict], min_chars: int = 40) -> dict[str, list[str]]:
    """Gather real clause spans per field to use as cross-document distractors."""
    out: dict[str, list[str]] = {}
    for row in rows:
        for field, value in row["gold"].items():
            if value is None:
                continue
            text = value.get("text", "").strip()
            if len(text) >= min_chars:
                out.setdefault(field, []).append(text)
    return out


def build_traps(rows: list[dict], distractors: dict[str, list[str]], per_row: int = 2) -> list[dict]:
    """Create up to ``per_row`` teaser traps per row, never reusing the row's own text."""
    traps: list[dict] = []
    for row in rows:
        absent = [f for f, v in row["gold"].items() if v is None]
        made = 0
        for field in absent:
            options = [
                d for d in distractors.get(field, [])
                if not is_supported(d, row["source"])
            ]
            if not options:
                continue
            traps.append(teaser_trap(row, field, options[row["id"].__hash__() % len(options)]))
            made += 1
            if made >= per_row:
                break
    return traps
