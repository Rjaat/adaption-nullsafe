"""Build NullSafe instruction rows from CUAD v1.

CUAD is a public contract dataset with span annotations for 41 clause
categories, including explicit "is_impossible" labels. We map 12 of them to a
fixed JSON contract, keep only contracts short enough that the whole document
fits the task window (so ``null`` really means absent), and split by contract
title to prevent leakage.

Usage:
    python -m nullsafe.build_dataset --cuad CUAD_v1/CUAD_v1.json --out-dir data
"""
from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

from .schema import field_names, load_schema


def _iter_contracts(cuad: dict):
    for doc in cuad.get("data", []):
        title = doc.get("title", "untitled")
        for para in doc.get("paragraphs", []):
            yield title, para.get("context", ""), para.get("qas", [])


def _answers_by_category(qas: list[dict]) -> dict[str, str | None]:
    """Map CUAD category -> first answer text, or None for is_impossible."""
    out: dict[str, str | None] = {}
    for qa in qas:
        qid = qa.get("id", "")
        if "__" not in qid:
            continue
        category = qid.rsplit("__", 1)[1]
        answers = qa.get("answers") or []
        text = answers[0].get("text") if answers else None
        if qa.get("is_impossible") or not text:
            out.setdefault(category, None)
        else:
            out[category] = text.strip()
    return out


def row_from(title: str, context: str, qas: list[dict], schema: dict) -> dict | None:
    by_cat = _answers_by_category(qas)
    gold = {}
    for key, spec in schema["fields"].items():
        text = by_cat.get(spec["cuad"])
        gold[key] = {"text": text} if text else None
    if all(v is None for v in gold.values()):
        return None
    return {
        "id": f"{title}::{hashlib.sha1(title.encode()).hexdigest()[:8]}",
        "title": title,
        "source": context,
        "gold": gold,
    }


def split_for(title: str, seed: int = 13) -> str:
    digest = hashlib.sha256(f"{seed}:{title}".encode()).hexdigest()[:8]
    bucket = int(digest, 16) % 100
    if bucket < 80:
        return "train"
    if bucket < 90:
        return "val"
    return "test"


def build_rows(cuad: dict, schema: dict, max_chars: int = 16000) -> list[dict]:
    rows = []
    for title, context, qas in _iter_contracts(cuad):
        if len(context) > max_chars:
            continue
        row = row_from(title, context, qas, schema)
        if row is not None:
            rows.append(row)
    return rows


def stats(rows: list[dict], schema: dict) -> dict:
    n = len(rows)
    present = Counter()
    for row in rows:
        for f in field_names(schema):
            if row["gold"].get(f) is not None:
                present[f] += 1
    return {
        "rows": n,
        "fields": {
            f: {
                "present": present[f],
                "present_rate": (present[f] / n) if n else None,
                "null_rate": (1 - present[f] / n) if n else None,
            }
            for f in field_names(schema)
        },
    }


def _write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--cuad", required=True, help="path to CUAD_v1.json")
    ap.add_argument("--out-dir", default="data")
    ap.add_argument("--max-chars", type=int, default=16000)
    ap.add_argument("--seed", type=int, default=13)
    ap.add_argument("--make-traps", action="store_true", help="also emit test_traps.jsonl")
    args = ap.parse_args(argv)

    schema = load_schema()
    with open(args.cuad, encoding="utf-8") as f:
        cuad = json.load(f)

    rows = build_rows(cuad, schema, args.max_chars)
    if not rows:
        raise SystemExit(
            f"no rows survived max_chars={args.max_chars}; raise the cap or use more contracts"
        )

    buckets = {"train": [], "val": [], "test": []}
    for row in rows:
        buckets[split_for(row["title"], args.seed)].append(row)

    out = Path(args.out_dir)
    for name, items in buckets.items():
        _write_jsonl(out / f"{name}.jsonl", items)
        print(f"{name}: {len(items)} rows")

    summary = stats(rows, schema)
    summary["splits"] = {k: len(v) for k, v in buckets.items()}
    (out / "stats.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary["splits"], indent=2))

    if args.make_traps:
        from .traps import build_traps, collect_distractors

        traps = build_traps(buckets["test"], collect_distractors(rows))
        _write_jsonl(out / "test_traps.jsonl", traps)
        print(f"test_traps: {len(traps)} rows")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
