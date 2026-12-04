"""Merge the NullSafe LoRA into Qwen3.5-4B and push the full weights to HF.

    set -a; . ./.env; set +a
    .venv/bin/modal run modal_merge.py

Environment overrides: BASE_MODEL, ADAPTER_DIR, HF_REPO.
"""
from __future__ import annotations

import os

import modal

BASE = os.environ.get("BASE_MODEL", "Qwen/Qwen3.5-4B")
ADAPTER_DIR = os.environ.get("ADAPTER_DIR", "models/nullsafe-adapter")
HF_REPO = os.environ.get("HF_REPO", "RJaat/nullsafe-qwen3.5-4b")

image = (
    modal.Image.debian_slim(python_version="3.12")
    .pip_install("torch", "transformers", "peft", "accelerate", "safetensors", "huggingface_hub")
    .add_local_dir(ADAPTER_DIR, remote_path="/adapter")
    .add_local_file("docs/MODEL-CARD.md", remote_path="/model-card.md")
)

app = modal.App("nullsafe-merge")


@app.function(
    image=image,
    gpu="A100-80GB",
    timeout=60 * 60,
    secrets=[modal.Secret.from_dict({"HF_TOKEN": os.environ.get("HF_TOKEN", "")})],
)
def merge_and_push(base: str = BASE, repo_id: str = HF_REPO) -> str:
    import os
    import shutil

    import torch
    import transformers
    from huggingface_hub import HfApi
    from peft import PeftModel
    from transformers import AutoConfig, AutoTokenizer

    cfg = AutoConfig.from_pretrained(base, trust_remote_code=True)
    cls_name = (cfg.architectures or [None])[0]
    model_cls = getattr(transformers, cls_name, None) if cls_name else None
    for fallback in ("AutoModelForImageTextToText", "AutoModelForVision2Seq", "AutoModelForCausalLM"):
        if model_cls is not None:
            break
        model_cls = getattr(transformers, fallback, None)
    if model_cls is None:
        raise RuntimeError(f"no model class found for architecture {cls_name}")
    print(f"architecture={cls_name} class={model_cls}", flush=True)

    model = model_cls.from_pretrained(
        base,
        torch_dtype=torch.bfloat16,
        device_map="cuda",
        trust_remote_code=True,
    )
    print("base loaded, attaching adapter", flush=True)
    model = PeftModel.from_pretrained(model, "/adapter")
    print("merging", flush=True)
    model = model.merge_and_unload()
    tokenizer = AutoTokenizer.from_pretrained(base, trust_remote_code=True)

    out = "/tmp/merged"
    model.save_pretrained(out, safe_serialization=True)
    tokenizer.save_pretrained(out)
    if os.path.exists("/model-card.md"):
        shutil.copy("/model-card.md", os.path.join(out, "README.md"))

    api = HfApi(token=os.environ["HF_TOKEN"])
    api.create_repo(repo_id, repo_type="model", exist_ok=True)
    print(f"uploading {out} -> {repo_id}", flush=True)
    api.upload_folder(folder_path=out, repo_id=repo_id, repo_type="model")
    return f"https://huggingface.co/{repo_id}"


@app.local_entrypoint()
def main() -> None:
    print(merge_and_push.remote())
