"""Build flat evaluation tables that Adaption's Visualize can chart.

    python scripts/make_eval_tables.py

Writes:
    data/adaption/eval_metrics.csv       aggregate, long format
    data/adaption/field_metrics.csv      per-field, long format
    data/adaption/field_null_rates.csv   dataset label distribution
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from nullsafe.scorer import load_jsonl_pairs, score_records  # noqa: E402
from nullsafe.schema import load_schema  # noqa: E402

HEADLINE = [
    ("schema_valid_rate", "schema_valid"),
    ("presence_f1", "presence_f1"),
    ("abstention_recall", "abstention_recall"),
    ("hallucination_rate", "hallucination_rate"),
    ("evidence_support_rate", "evidence_support"),
    ("value_match_rate", "value_match"),
]


def headline(report: dict, key: str):
    return report["micro"]["f1"] if key == "presence_f1" else report.get(key)


def common_ids(path_a: str, path_b: str) -> set[str]:
    a = {json.loads(line)["id"] for line in open(path_a) if line.strip()}
    b = {json.loads(line)["id"] for line in open(path_b) if line.strip()}
    return a & b


def filter_preds(src: str, dst: Path, keep: set[str]) -> None:
    with open(dst, "w") as f:
        for line in open(src):
            if line.strip() and json.loads(line)["id"] in keep:
                f.write(line)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="data/adaption")
    args = ap.parse_args(argv)
    schema = load_schema()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    test = {
        "base": score_records(load_jsonl_pairs("data/test_fit.jsonl", "data/preds_base.jsonl"), schema),
        "tuned": score_records(load_jsonl_pairs("data/test_fit.jsonl", "data/preds_tuned.jsonl"), schema),
    }

    keep = common_ids("data/preds_base_traps.jsonl", "data/preds_tuned_traps.jsonl")
    base_c = out / "_base_traps_common.jsonl"
    tuned_c = out / "_tuned_traps_common.jsonl"
    filter_preds("data/preds_base_traps.jsonl", base_c, keep)
    filter_preds("data/preds_tuned_traps.jsonl", tuned_c, keep)
    traps = {
        "base": score_records(load_jsonl_pairs("data/test_traps_fit.jsonl", str(base_c)), schema),
        "tuned": score_records(load_jsonl_pairs("data/test_traps_fit.jsonl", str(tuned_c)), schema),
    }

    # aggregate long table
    with open(out / "eval_metrics.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["model", "split", "rows", "metric", "value"])
        for split, reports in (("test", test), ("traps", traps)):
            for model, rep in reports.items():
                for key, label in HEADLINE:
                    w.writerow([model, split, rep["rows"], label, headline(rep, key)])

    # per-field long table
    with open(out / "field_metrics.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["model", "split", "rows", "field", "present_rate", "precision", "recall",
                    "f1", "abstention_recall", "hallucination_rate", "evidence_support_rate",
                    "value_match_rate"])
        for split, reports in (("test", test), ("traps", traps)):
            for model, rep in reports.items():
                for field, m in rep["fields"].items():
                    rows = rep["rows"]
                    present_rate = (rows - m["gold_absent"]) / rows if rows else None
                    w.writerow([model, split, rows, field, present_rate, m["precision"],
                                m["recall"], m["f1"], m["abstention_recall"],
                                m["hallucination_rate"], m["evidence_support_rate"],
                                m["value_match_rate"]])

    # dataset label distribution
    stats = json.loads(Path("data/stats.json").read_text())
    with open(out / "field_null_rates.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["field", "present", "present_rate", "null_rate"])
        for field, m in stats["fields"].items():
            w.writerow([field, m["present"], m["present_rate"], m["null_rate"]])

    for name in ("_base_traps_common.jsonl", "_tuned_traps_common.jsonl"):
        (out / name).unlink(missing_ok=True)

    print(f"wrote tables to {out}")
    for p in sorted(out.glob("*.csv")):
        print(" ", p)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
