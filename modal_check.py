"""Smoke-test the published merged model on Modal.

    set -a; . ./.env; set +a
    .venv/bin/modal run modal_check.py
"""
from __future__ import annotations

import os

import modal

MODEL_ID = os.environ.get("MODEL_ID", "RJaat/nullsafe-qwen3.5-4b")

image = (
    modal.Image.debian_slim(python_version="3.12")
    .pip_install("torch", "transformers", "accelerate", "safetensors")
    .add_local_file("examples/sample_contract.txt", remote_path="/contract.txt")
    .add_local_dir("src/nullsafe", remote_path="/nullsafe_src/nullsafe")
    .add_local_file("schema/contract_clauses.json", remote_path="/contract_clauses.json")
)

app = modal.App("nullsafe-check")


@app.function(
    image=image,
    gpu="A100-80GB",
    timeout=30 * 60,
    secrets=[modal.Secret.from_dict({"HF_TOKEN": os.environ.get("HF_TOKEN", "")})],
)
def check(model_id: str = MODEL_ID) -> dict:
    import json
    import sys

    import torch
    import transformers

    sys.path.insert(0, "/nullsafe_src")
    from nullsafe.prompts import flattened_instruction
    from nullsafe.schema import load_schema, validate_output
    from nullsafe.scorer import extract_json

    schema = load_schema("/contract_clauses.json")
    text = open("/contract.txt", encoding="utf-8").read()
    instruction = flattened_instruction(text, schema)

    cfg = transformers.AutoConfig.from_pretrained(model_id)
    cls_name = (cfg.architectures or [None])[0]
    cls = getattr(transformers, cls_name, None) if cls_name else None
    for fallback in ("AutoModelForImageTextToText", "AutoModelForCausalLM"):
        if cls is not None:
            break
        cls = getattr(transformers, fallback, None)
    print("class:", cls, flush=True)

    tok = transformers.AutoTokenizer.from_pretrained(model_id)
    model = cls.from_pretrained(model_id, torch_dtype=torch.bfloat16, device_map="cuda")
    msgs = [{"role": "user", "content": instruction}]
    try:
        prompt = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True,
                                         enable_thinking=False)
    except TypeError:
        prompt = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
    inputs = tok(prompt, return_tensors="pt").to(model.device)
    with torch.no_grad():
        out = model.generate(**inputs, max_new_tokens=1024, do_sample=False)
    raw = tok.decode(out[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True)
    obj = extract_json(raw)
    ok, errors = validate_output(obj, schema) if obj else (False, ["no JSON"])
    return {"schema_valid": ok, "errors": errors, "output": obj, "raw_head": raw[:300]}


@app.local_entrypoint()
def main() -> None:
    import json
    print(json.dumps(check.remote(), indent=2, ensure_ascii=False))
