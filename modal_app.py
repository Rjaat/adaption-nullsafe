"""Serve Qwen3.5-4B (base or NullSafe LoRA) on Modal as an OpenAI-compatible API.

    # once
    pip install "modal>=1.0"
    modal token set --token-id ... --token-secret ...

    # deploy both (prints one URL per function)
    modal deploy modal_app.py
    # or ephemeral dev URLs
    modal serve modal_app.py

Then:
    export BASELINE_BASE_URL=<url>/v1
    export BASELINE_MODEL=Qwen/Qwen3.5-4B
    python scripts/baseline.py --eval data/test.jsonl --out data/preds_base.jsonl

For the tuned endpoint, vLLM applies the LoRA adapter at request time:
    --model nullsafe
    (or keep the base id and pass the adapter with --lora-modules)

Cost control: `scaledown_window` keeps the GPU warm for 5 minutes after the last
request, then scales to zero.
"""
from __future__ import annotations

import os
import subprocess

import modal

BASE_MODEL = os.environ.get("BASE_MODEL", "Qwen/Qwen3.5-4B")
ADAPTER_DIR = os.environ.get("ADAPTER_DIR", "models/nullsafe-adapter")
MAX_MODEL_LEN = os.environ.get("MAX_MODEL_LEN", "131072")
GPU = os.environ.get("MODAL_GPU", "A100-80GB")

vllm_image = (
    modal.Image.debian_slim(python_version="3.12")
    .pip_install("vllm", "huggingface_hub[hf_transfer]")
    .env({
        "HF_HUB_ENABLE_HF_TRANSFER": "1",
        "VLLM_USE_V1": "1",
    })
)

tuned_image = vllm_image.add_local_dir(ADAPTER_DIR, remote_path="/adapter")

app = modal.App("nullsafe-vllm")

hf_secret = modal.Secret.from_dict({"HF_TOKEN": os.environ.get("HF_TOKEN", "")})


def _launch(extra: list[str]) -> None:
    cmd = [
        "vllm", "serve", BASE_MODEL,
        "--host", "0.0.0.0",
        "--port", "8000",
        "--max-model-len", MAX_MODEL_LEN,
        "--gpu-memory-utilization", "0.92",
        "--trust-remote-code",
        *extra,
    ]
    print("launching:", " ".join(cmd), flush=True)
    subprocess.Popen(cmd)


@app.function(
    image=vllm_image,
    gpu=GPU,
    timeout=2 * 60 * 60,
    scaledown_window=5 * 60,
    max_containers=1,
    secrets=[hf_secret],
)
@modal.web_server(port=8000, startup_timeout=30 * 60)
def serve_base() -> None:
    _launch([])


@app.function(
    image=tuned_image,
    gpu=GPU,
    timeout=2 * 60 * 60,
    scaledown_window=5 * 60,
    max_containers=1,
    secrets=[hf_secret],
)
@modal.web_server(port=8000, startup_timeout=30 * 60)
def serve_tuned() -> None:
    _launch([
        "--enable-lora",
        "--lora-modules", "nullsafe=/adapter",
        "--max-lora-rank", "16",
    ])
