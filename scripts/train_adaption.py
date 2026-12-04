"""Launch an AutoScientist SFT run on the NullSafe dataset.

    python scripts/train_adaption.py --dataset-id <id> --max-iterations 1
"""
from __future__ import annotations

import argparse
import json
import sys
import time

from adaption import Adaption

MODEL = "Qwen/Qwen3.5-4B"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset-id", required=True)
    ap.add_argument("--model", default=MODEL)
    ap.add_argument("--max-iterations", type=int, default=1)
    ap.add_argument("--target-win-rate", type=float, default=0.7)
    ap.add_argument("--general-rows", type=int, default=0)
    ap.add_argument("--poll-seconds", type=int, default=30)
    ap.add_argument("--detach", action="store_true", help="create the run and exit without polling")
    args = ap.parse_args(argv)

    client = Adaption()
    run = client.autoscientist.create(
        dataset_id=args.dataset_id,
        model=args.model,
        training_method="instruction",
        data_format="chat",
        column_mapping={"prompt": "original_prompt", "completion": "original_completion"},
        max_iterations=args.max_iterations,
        target_win_rate=args.target_win_rate,
        augmentation_domain_rows=0,
        augmentation_general_rows=args.general_rows,
        idempotency_key=f"nullsafe-{args.dataset_id}-{args.max_iterations}-{args.general_rows}",
    )
    print("RUN_ID:", run.id)
    print(json.dumps({
        "id": run.id,
        "status": run.status,
        "model": run.model,
        "max_iterations": run.max_iterations,
        "target_win_rate": run.target_win_rate,
    }, indent=2))

    if args.detach:
        return 0

    while True:
        current = client.autoscientist.get(run.id)
        print(f"[{time.strftime('%H:%M:%S')}] status={current.status} "
              f"iterations={current.iterations_completed}/{current.max_iterations} "
              f"best_win_rate={current.best_win_rate}", file=sys.stderr)
        if current.status in ("succeeded", "failed", "cancelled"):
            print(json.dumps({
                "id": current.id,
                "status": current.status,
                "best_win_rate": current.best_win_rate,
                "download_available": current.download_available,
                "error": current.error,
                "best_hyperparams": current.best_hyperparams,
            }, indent=2, default=str))
            return 0 if current.status == "succeeded" else 1
        time.sleep(args.poll_seconds)


if __name__ == "__main__":
    raise SystemExit(main())
