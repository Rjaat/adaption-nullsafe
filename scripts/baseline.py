"""Score any OpenAI-compatible chat endpoint on a NullSafe eval split.

    export BASELINE_BASE_URL=http://localhost:8000/v1
    export BASELINE_MODEL=Qwen/Qwen3.5-4B
    python scripts/baseline.py --eval data/test.jsonl --out data/preds_base.jsonl
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from nullsafe.prompts import flattened_instruction  # noqa: E402
from nullsafe.scorer import score_records  # noqa: E402
from nullsafe.schema import load_schema  # noqa: E402


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """Surface 3xx to the caller so we can preserve POST (Modal needs this)."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


_OPENER = urllib.request.build_opener(_NoRedirect)


def call(base_url: str, api_key: str, model: str, msgs: list[dict], timeout: int,
         max_tokens: int = 2048, no_think: bool = True, retries: int = 3) -> str:
    body = json.dumps({
        "model": model,
        "messages": msgs,
        "temperature": 0,
        "max_tokens": max_tokens,
        **({"chat_template_kwargs": {"enable_thinking": False}} if no_think else {}),
    }).encode()
    headers = {"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"}
    url = base_url.rstrip("/") + "/chat/completions"

    last = None
    for attempt in range(retries):
        try:
            # Modal returns 303 to a browser loading page while a container starts.
            # That Location is GET-only, so the correct client behaviour is to wait
            # and retry the original POST, not to follow it.
            for _ in range(60):
                req = urllib.request.Request(url, data=body, headers=headers, method="POST")
                try:
                    with _OPENER.open(req, timeout=timeout) as resp:
                        data = json.loads(resp.read())
                    return data["choices"][0]["message"]["content"]
                except urllib.error.HTTPError as exc:
                    if exc.code in (301, 302, 303, 307, 308):
                        time.sleep(5)
                        continue
                    raise
            raise RuntimeError("container did not become ready")
        except (urllib.error.URLError, TimeoutError, KeyError, RuntimeError) as exc:
            last = exc
            time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"request failed after {retries} attempts: {last}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--eval", required=True)
    ap.add_argument("--out", required=True, help="predictions jsonl")
    ap.add_argument("--report", default=None, help="scores json (default: <out>.report.json)")
    ap.add_argument("--base-url", default=os.getenv("BASELINE_BASE_URL", "http://localhost:8000/v1"))
    ap.add_argument("--model", default=os.getenv("BASELINE_MODEL", "Qwen/Qwen3.5-4B"))
    ap.add_argument("--api-key", default=os.getenv("BASELINE_API_KEY", "none"))
    ap.add_argument("--timeout", type=int, default=600)
    ap.add_argument("--max-tokens", type=int, default=2048)
    ap.add_argument("--think", action="store_true",
                    help="keep the model's reasoning mode (default: disabled via chat template)")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--fresh", action="store_true",
                    help="ignore any existing predictions file and start over")
    args = ap.parse_args(argv)

    schema = load_schema()
    rows = [json.loads(line) for line in open(args.eval, encoding="utf-8") if line.strip()]
    if args.limit:
        rows = rows[: args.limit]

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    existing: dict[str, dict] = {}
    if out_path.exists() and not args.fresh:
        for line in open(out_path, encoding="utf-8"):
            if line.strip():
                rec = json.loads(line)
                existing[rec["id"]] = rec

    todo = [row for row in rows if row["id"] not in existing]
    if existing:
        print(f"resuming: {len(existing)} done, {len(todo)} to go", file=sys.stderr)

    with open(out_path, "a" if existing else "w", encoding="utf-8") as f:
        for i, row in enumerate(todo, 1):
            content = call(args.base_url, args.api_key, args.model,
                           [{"role": "user", "content": flattened_instruction(row["source"], schema)}],
                           args.timeout, args.max_tokens, no_think=not args.think)
            rec = {"id": row["id"], "output": content}
            existing[row["id"]] = rec
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            f.flush()
            print(f"[{i}/{len(todo)}] {row['id']}", file=sys.stderr)

    scored = [r for r in rows if r["id"] in existing]
    if len(scored) < len(rows):
        print(f"warning: {len(rows) - len(scored)} rows missing; report covers {len(scored)}",
              file=sys.stderr)

    report = score_records(
        [{"gold": r["gold"], "pred": existing[r["id"]]["output"], "source": r["source"]}
         for r in scored],
        schema,
    )
    report_path = Path(args.report) if args.report else out_path.with_suffix(".report.json")
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

    headline = {k: report[k] for k in (
        "rows", "schema_valid_rate", "abstention_recall", "hallucination_rate", "evidence_support_rate"
    )}
    headline["presence_f1"] = report["micro"]["f1"]
    print(json.dumps(headline, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
