"""Merge an AutoScientist LoRA checkpoint into the base model for release.

    python scripts/merge_lora.py \
        --checkpoint models/<run-id> \
        --base Qwen/Qwen3.5-4B \
        --out models/nullsafe-merged \
        --push-to-hub <hf-user>/nullsafe-qwen3.5-4b

Needs torch + transformers + peft (install on the GPU machine):
    pip install torch transformers peft huggingface_hub

If the checkpoint is already a full model (no adapter_config.json), files are copied.
"""
from __future__ import annotations

import argparse
import shutil
from pathlib import Path


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--checkpoint", required=True, help="extracted checkpoint directory")
    ap.add_argument("--base", default="Qwen/Qwen3.5-4B")
    ap.add_argument("--out", required=True)
    ap.add_argument("--device", default="cpu", choices=["cpu", "cuda"])
    ap.add_argument("--push-to-hub", default=None)
    args = ap.parse_args(argv)

    src = Path(args.checkpoint)
    out = Path(args.out)
    if not src.exists():
        raise SystemExit(f"checkpoint not found: {src}")

    is_adapter = (src / "adapter_config.json").exists()
    out.mkdir(parents=True, exist_ok=True)

    if not is_adapter:
        print("no adapter_config.json — treating checkpoint as a full model")
        for item in src.iterdir():
            target = out / item.name
            if item.is_dir():
                shutil.copytree(item, target, dirs_exist_ok=True)
            else:
                shutil.copy2(item, target)
        tokenizer_src = src
    else:
        import torch
        from peft import PeftModel
        from transformers import AutoModelForCausalLM, AutoTokenizer

        print(f"loading base {args.base} on {args.device}")
        base = AutoModelForCausalLM.from_pretrained(
            args.base,
            torch_dtype=torch.bfloat16 if args.device == "cuda" else torch.float32,
            device_map=args.device,
        )
        tokenizer = AutoTokenizer.from_pretrained(args.base)
        print(f"attaching adapter {src}")
        model = PeftModel.from_pretrained(base, str(src))
        model = model.merge_and_unload()
        model.save_pretrained(out, safe_serialization=True)
        tokenizer.save_pretrained(out)
        tokenizer_src = args.base
        print(f"merged -> {out}")

    if args.push_to_hub:
        from huggingface_hub import HfApi

        api = HfApi()
        api.create_repo(args.push_to_hub, exist_ok=True)
        api.upload_folder(folder_path=str(out), repo_id=args.push_to_hub)
        print(f"pushed -> https://huggingface.co/{args.push_to_hub}")

    print("done:", out)
    print("tokenizer source:", tokenizer_src)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
