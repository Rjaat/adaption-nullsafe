"""Download the best checkpoint from an AutoScientist run.

    python scripts/download_checkpoint.py --run-id 31d150c1-...

Writes models/<run-id>.tgz. Pass --extract to unpack next to it.
"""
from __future__ import annotations

import argparse
import tarfile
from pathlib import Path

from adaption import Adaption


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--out-dir", default="models")
    ap.add_argument("--extract", action="store_true")
    args = ap.parse_args(argv)

    client = Adaption()
    run = client.autoscientist.get(args.run_id)
    print(f"status={run.status} download_available={run.download_available}")
    if not run.download_available:
        print("checkpoint not available yet (run not succeeded?)")
        return 1

    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    archive = out / f"{args.run_id}.tgz"

    with client.autoscientist.with_streaming_response.download(args.run_id) as response:
        response.stream_to_file(archive)
    print(f"saved {archive} ({archive.stat().st_size / 1e6:.1f} MB)")

    if args.extract:
        target = out / args.run_id
        target.mkdir(exist_ok=True)
        with tarfile.open(archive) as tar:
            tar.extractall(target, filter="data")
        print(f"extracted to {target}")
        for path in sorted(target.rglob("*"))[:40]:
            print("  ", path.relative_to(target))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
