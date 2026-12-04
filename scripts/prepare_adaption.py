"""Export NullSafe splits to Adaption's instruction/response format.

Adds adversarial trap rows to the training split so the model sees the same
contract both clean and with an out-of-scope distractor.

    python scripts/prepare_adaption.py
"""
from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from nullsafe.prompts import flattened_instruction  # noqa: E402
from nullsafe.schema import load_schema  # noqa: E402
from nullsafe.traps import build_traps, collect_distractors, negation_trap  # noqa: E402


def load(path: Path) -> list[dict]:
    return [json.loads(line) for line in open(path, encoding="utf-8") if line.strip()]


def to_row(row: dict, schema: dict) -> dict:
    return {
        "id": row["id"],
        "instruction": flattened_instruction(row["source"], schema),
        "response": json.dumps(row["gold"], ensure_ascii=False),
    }


def write(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"{path}: {len(rows)} rows")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", default="data")
    ap.add_argument("--out-dir", default="data/adaption")
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args(argv)

    schema = load_schema()
    data = Path(args.data_dir)
    train = load(data / "train.jsonl")
    val = load(data / "val.jsonl")
    all_rows = train + val + load(data / "test.jsonl")

    rng = random.Random(args.seed)

    # One teaser trap per training contract (absent field + cross-document text).
    distractors = collect_distractors(all_rows)
    teasers = build_traps(train, distractors, per_row=1)

    # A slice of negation traps ("this Agreement contains no X").
    negations = []
    for row in rng.sample(train, k=min(len(train), 200)):
        absent = [f for f, v in row["gold"].items() if v is None]
        if absent:
            negations.append(negation_trap(row, rng.choice(absent)))

    augmented = train + teasers + negations
    rng.shuffle(augmented)

    out = Path(args.out_dir)
    write(out / "train.jsonl", [to_row(r, schema) for r in augmented])
    write(out / "val.jsonl", [to_row(r, schema) for r in val])
    write(out / "pilot.jsonl", [to_row(r, schema) for r in augmented[:24]])

    print(f"train composition: base={len(train)} teaser={len(teasers)} negation={len(negations)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
