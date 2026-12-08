"""Generate charts for the writeup / Visualize collection.

    python scripts/make_charts.py

Reads results/*.report.json, data/stats.json and the trainer state, writes PNGs to
results/charts/ plus a CSV of the headline numbers.
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

BASE_COLOR = "#4C72B0"
TUNED_COLOR = "#DD8452"


def load(path: str):
    p = Path(path)
    return json.loads(p.read_text()) if p.exists() else None


def metric(report: dict, key: str):
    if report is None:
        return None
    if key == "presence_f1":
        return report["micro"]["f1"]
    return report.get(key)


def headline_chart(base: dict, tuned: dict, out: Path, title: str) -> None:
    metrics = [
        ("schema_valid_rate", "schema\nvalid"),
        ("presence_f1", "presence\nF1"),
        ("abstention_recall", "abstention\nrecall"),
        ("hallucination_rate", "hallucination\n(lower better)"),
        ("evidence_support_rate", "verbatim\nevidence"),
    ]
    labels = [m[1] for m in metrics]
    b = [metric(base, m[0]) or 0 for m in metrics]
    t = [metric(tuned, m[0]) or 0 for m in metrics]

    x = range(len(metrics))
    width = 0.38
    fig, ax = plt.subplots(figsize=(9, 4.8))
    bars_b = ax.bar([i - width / 2 for i in x], b, width, label="Base Qwen3.5-4B", color=BASE_COLOR)
    bars_t = ax.bar([i + width / 2 for i in x], t, width, label="NullSafe", color=TUNED_COLOR)

    for bars in (bars_b, bars_t):
        for bar in bars:
            h = bar.get_height()
            ax.annotate(f"{h:.2f}", (bar.get_x() + bar.get_width() / 2, h),
                        xytext=(0, 3), textcoords="offset points", ha="center", fontsize=8)

    ax.set_xticks(list(x))
    ax.set_xticklabels(labels, fontsize=9)
    ax.set_ylim(0, 1.08)
    ax.set_ylabel("score")
    ax.set_title(title)
    ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=2)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=160)
    plt.close(fig)


def field_chart(stats: dict, out: Path) -> None:
    fields = stats["fields"]
    items = sorted(fields.items(), key=lambda kv: kv[1]["null_rate"])
    names = [k.replace("_", " ") for k, _ in items]
    nulls = [v["null_rate"] * 100 for _, v in items]

    fig, ax = plt.subplots(figsize=(8.5, 5.2))
    bars = ax.barh(names, nulls, color=BASE_COLOR)
    for bar, value in zip(bars, nulls):
        ax.annotate(f"{value:.0f}%", (bar.get_width(), bar.get_y() + bar.get_height() / 2),
                    xytext=(4, 0), textcoords="offset points", va="center", fontsize=8)
    ax.set_xlim(0, 105)
    ax.set_xlabel("% of contracts where the clause is absent (label = null)")
    ax.set_title("How often each field is null in CUAD")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(out, dpi=160)
    plt.close(fig)


def loss_chart(trainer_state: dict, out: Path) -> None:
    log = [e for e in trainer_state.get("log_history", []) if "loss" in e and "step" in e]
    if not log:
        return
    steps = [e["step"] for e in log]
    losses = [e["loss"] for e in log]

    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.plot(steps, losses, color=TUNED_COLOR, linewidth=1.8)
    ax.set_xlabel("step")
    ax.set_ylabel("training loss")
    ax.set_title("AutoScientist SFT, 1 epoch (34 steps)")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(out, dpi=160)
    plt.close(fig)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default="results")
    ap.add_argument("--stats", default="data/stats.json")
    ap.add_argument("--trainer-state", default="models/31d150c1-f60e-48b9-a0ea-a4626c609c38/trainer_state.json")
    ap.add_argument("--out", default="results/charts")
    args = ap.parse_args(argv)

    out = Path(args.out)
    base = load(f"{args.results}/base_test.report.json")
    tuned = load(f"{args.results}/tuned_test.report.json")
    base_t = load(f"{args.results}/base_traps.report.json")
    tuned_t = load(f"{args.results}/tuned_traps.report.json")
    stats = load(args.stats)
    trainer = load(args.trainer_state)

    if base and tuned:
        headline_chart(base, tuned, out / "headline_metrics.png",
                       "Held-out contracts (n=53): base vs tuned")
    if base_t and tuned_t:
        headline_chart(base_t, tuned_t, out / "trap_metrics.png",
                       f"Trap variants: base (n={base_t['rows']}) vs tuned (n={tuned_t['rows']})")
    if stats:
        field_chart(stats, out / "field_null_rates.png")
    if trainer:
        loss_chart(trainer, out / "training_loss.png")

    out.mkdir(parents=True, exist_ok=True)
    with open(out / "metrics.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["metric", "base", "tuned"])
        for key in ("schema_valid_rate", "presence_f1", "abstention_recall",
                    "hallucination_rate", "evidence_support_rate", "value_match_rate"):
            w.writerow([key, metric(base, key), metric(tuned, key)])
    print(f"wrote charts to {out}")
    for p in sorted(out.iterdir()):
        print(" ", p)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
