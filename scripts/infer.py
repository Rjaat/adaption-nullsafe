"""Run NullSafe on a contract, locally or against an OpenAI-compatible endpoint.

Local (needs torch + transformers + the 9 GB model):
    python scripts/infer.py --offline --contract examples/sample_contract.txt

Endpoint (vLLM or Modal):
    python scripts/infer.py --base-url http://localhost:8000/v1 \
        --model RJaat/nullsafe-qwen3.5-4b --contract examples/sample_contract.txt
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from nullsafe.prompts import flattened_instruction  # noqa: E402
from nullsafe.schema import load_schema, validate_output  # noqa: E402
from nullsafe.scorer import extract_json  # noqa: E402


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


_OPENER = urllib.request.build_opener(_NoRedirect)


def call_endpoint(base_url: str, model: str, instruction: str, api_key: str,
                  max_tokens: int, timeout: int = 600) -> str:
    body = json.dumps({
        "model": model,
        "messages": [{"role": "user", "content": instruction}],
        "temperature": 0,
        "max_tokens": max_tokens,
        "chat_template_kwargs": {"enable_thinking": False},
    }).encode()
    url = base_url.rstrip("/") + "/chat/completions"
    headers = {"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"}
    for _ in range(60):
        req = urllib.request.Request(url, data=body, headers=headers, method="POST")
        try:
            with _OPENER.open(req, timeout=timeout) as resp:
                return json.loads(resp.read())["choices"][0]["message"]["content"]
        except urllib.error.HTTPError as exc:
            if exc.code in (301, 302, 303, 307, 308):
                time.sleep(5)   # Modal cold start: retry the original POST
                continue
            raise
    raise RuntimeError("endpoint did not become ready")


def call_local(model_id: str, instruction: str, max_tokens: int) -> str:
    import torch
    import transformers

    cfg = transformers.AutoConfig.from_pretrained(model_id, trust_remote_code=True)
    cls_name = (cfg.architectures or [None])[0]
    cls = getattr(transformers, cls_name, None) if cls_name else None
    for fallback in ("AutoModelForImageTextToText", "AutoModelForCausalLM"):
        if cls is not None:
            break
        cls = getattr(transformers, fallback, None)

    tokenizer = transformers.AutoTokenizer.from_pretrained(model_id, trust_remote_code=True)
    model = cls.from_pretrained(
        model_id, torch_dtype=torch.bfloat16, device_map="auto", trust_remote_code=True
    )
    messages = [{"role": "user", "content": instruction}]
    try:
        prompt = tokenizer.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True, enable_thinking=False
        )
    except TypeError:
        prompt = tokenizer.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True
        )
    inputs = tokenizer(prompt, return_tensors="pt").to(model.device)
    with torch.no_grad():
        out = model.generate(**inputs, max_new_tokens=max_tokens, do_sample=False)
    return tokenizer.decode(out[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--contract", help="path to a text file")
    src.add_argument("--text", help="contract text inline")
    ap.add_argument("--offline", action="store_true", help="load the model with transformers")
    ap.add_argument("--base-url", default=None)
    ap.add_argument("--api-key", default="none")
    ap.add_argument("--model", default="RJaat/nullsafe-qwen3.5-4b")
    ap.add_argument("--max-tokens", type=int, default=2048)
    args = ap.parse_args(argv)

    text = Path(args.contract).read_text(encoding="utf-8") if args.contract else args.text
    schema = load_schema()
    instruction = flattened_instruction(text, schema)

    if args.offline:
        raw = call_local(args.model, instruction, args.max_tokens)
    elif args.base_url:
        raw = call_endpoint(args.base_url, args.model, instruction, args.api_key, args.max_tokens)
    else:
        raise SystemExit("pass --offline or --base-url")

    parsed = extract_json(raw)
    ok, errors = validate_output(parsed, schema) if parsed else (False, ["no JSON object"])
    print(json.dumps(parsed if parsed else raw, indent=2, ensure_ascii=False))
    print(f"\n# schema_valid={ok}", file=sys.stderr)
    if errors:
        print(f"# errors: {errors}", file=sys.stderr)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
