"""Build results/REPORT.md from scorer outputs.

    python scripts/make_report.py \
        --base data/preds_base.report.json \
        --tuned data/preds_tuned.report.json \
        --base-traps data/preds_base_traps.report.json \
        --tuned-traps data/preds_tuned_traps.report.json \
        --out results/REPORT.md
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

METRICS = [
    ("schema_valid_rate", "schema_valid", lambda r: r["schema_valid_rate"]),
    ("presence_f1", "presence_f1", lambda r: r["micro"]["f1"]),
    ("abstention_recall", "abstention_recall", lambda r: r["abstention_recall"]),
    ("hallucination_rate", "hallucination_rate", lambda r: r["hallucination_rate"]),
    ("evidence_support_rate", "evidence_support", lambda r: r["evidence_support_rate"]),
    ("value_match_rate", "value_match", lambda r: r.get("value_match_rate")),
]


def load(path: str | None) -> dict | None:
    if not path:
        return None
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def fmt(value) -> str:
    if value is None:
        return "n/a"
    return f"{value:.3f}" if isinstance(value, float) else str(value)


def row(name: str, base: dict | None, tuned: dict | None, getter) -> str:
    b = getter(base) if base else None
    t = getter(tuned) if tuned else None
    delta = (t - b) if isinstance(b, (int, float)) and isinstance(t, (int, float)) else None
    sign = "+" if isinstance(delta, (int, float)) and delta >= 0 else ""
    return f"| {name} | {fmt(b)} | {fmt(t)} | {sign}{fmt(delta)} |"


def table(title: str, base: dict | None, tuned: dict | None) -> list[str]:
    lines = [f"### {title}", "", "| Metric | Base | Tuned | Δ |", "|---|---|---|---|"]
    lines += [row(label, base, tuned, getter) for _, label, getter in METRICS]
    lines.append("")
    return lines


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--tuned", required=True)
    ap.add_argument("--base-traps")
    ap.add_argument("--tuned-traps")
    ap.add_argument("--out", default="results/REPORT.md")
    ap.add_argument("--model", default="Qwen/Qwen3.5-4B")
    args = ap.parse_args(argv)

    base, tuned = load(args.base), load(args.tuned)
    base_t, tuned_t = load(args.base_traps), load(args.tuned_traps)

    lines = [
        "# NullSafe — evaluation report",
        "",
        f"Base model: `{args.model}`. Same eval file and harness for both columns.",
        "",
    ]
    lines += table("Held-out contracts", base, tuned)
    if base_t or tuned_t:
        lines += table("Trap variants", base_t, tuned_t)
    lines += [
        "## Reading this",
        "",
        "- `abstention_recall` = of absent clauses, how many were correctly nulled.",
        "- `hallucination_rate` = of absent clauses, how many were wrongly filled.",
        "- An all-null model gets a perfect hallucination rate and 0 F1; read both.",
        "",
    ]

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
