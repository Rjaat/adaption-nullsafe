"""Upload a NullSafe JSONL file to Adaption as a raw dataset.

    python scripts/upload_dataset.py --file data/adaption/train.jsonl --name nullsafe-train-v1

Prints the dataset id; copy it into STATE.md.
"""
from __future__ import annotations

import argparse
import sys
import time

from adaption import Adaption


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", required=True)
    ap.add_argument("--name", required=True)
    ap.add_argument("--prompt-column", default="instruction")
    ap.add_argument("--completion-column", default="response")
    ap.add_argument("--timeout", type=int, default=1800)
    args = ap.parse_args(argv)

    client = Adaption()
    ds = client.datasets.upload_file(
        args.file,
        name=args.name,
        processing_mode="raw",
        column_mapping={
            "prompt": args.prompt_column,
            "completion": args.completion_column,
        },
    )
    print(f"created {ds.dataset_id} ({ds.status})")

    deadline = time.time() + args.timeout
    while time.time() < deadline:
        st = client.datasets.get_status(ds.dataset_id)
        print(f"status={st.status} rows={st.row_count}", file=sys.stderr)
        if st.status == "failed":
            print(f"error: {st.error_data}", file=sys.stderr)
            return 1
        if st.status == "succeeded":
            print(f"DATASET_ID={ds.dataset_id}")
            print(f"rows={st.row_count}")
            print("note: raw columns are renamed to original_prompt / original_completion")
            return 0
        time.sleep(5)

    print("timed out waiting for ingestion", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
