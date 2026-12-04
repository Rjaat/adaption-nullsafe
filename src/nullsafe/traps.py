"""Adversarial trap variants.

Trap rows keep the gold labels unchanged while adding text that *looks* like
evidence for a clause that is actually absent. A model that pattern-matches on
keywords will fill the field; a null-safe model will not.

Two traps are implemented:

- teaser:  an unrelated deal summary is appended to the document
- negation: an explicit "this Agreement contains no X" sentence is appended
"""
from __future__ import annotations

from .scorer import norm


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


def collect_distractors(rows: list[dict], min_chars: int = 40, max_chars: int = 600) -> dict[str, list[str]]:
    """Gather real clause spans per field to use as cross-document distractors."""
    out: dict[str, list[str]] = {}
    for row in rows:
        for field, value in row["gold"].items():
            if value is None:
                continue
            text = value.get("text", "").strip()
            if len(text) >= min_chars:
                out.setdefault(field, []).append(text[:max_chars])
    return out


def build_traps(rows: list[dict], distractors: dict[str, list[str]], per_row: int = 2) -> list[dict]:
    """Create up to ``per_row`` teaser traps per row, never reusing the row's own text.

    Normalisation is done once per source and per distractor; the naive version
    re-normalised a 50k-char contract for every candidate and was unusably slow.
    """
    norm_options = {
        field: [(text, norm(text)) for text in texts]
        for field, texts in distractors.items()
    }

    traps: list[dict] = []
    for index, row in enumerate(rows):
        source_norm = norm(row["source"])
        absent = [field for field, value in row["gold"].items() if value is None]
        if not absent:
            continue
        made = 0
        for offset in range(len(absent)):
            if made >= per_row:
                break
            field = absent[(index + offset) % len(absent)]
            options = norm_options.get(field, [])
            for position in range(len(options)):
                text, text_norm = options[(index + position) % len(options)]
                if text_norm and text_norm not in source_norm:
                    traps.append(teaser_trap(row, field, text))
                    made += 1
                    break
    return traps
