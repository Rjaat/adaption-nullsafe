"""Write Kaggle model metadata into a folder that contains the merged weights.

    python scripts/prepare_kaggle.py --out models/nullsafe-merged

Then:
    kaggle models create -p models/nullsafe-merged
    kaggle models variations create -p models/nullsafe-merged
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

OWNER = "meraaz"
MODEL_SLUG = "nullsafe-qwen3-5-4b"
VARIATION_SLUG = "pytorch"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, help="folder containing the merged model files")
    ap.add_argument("--card", default="docs/MODEL-CARD.md")
    ap.add_argument("--private", action="store_true")
    args = ap.parse_args(argv)

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    description = Path(args.card).read_text(encoding="utf-8")

    model_meta = {
        "ownerSlug": OWNER,
        "title": "NullSafe Qwen3.5-4B",
        "slug": MODEL_SLUG,
        "subtitle": "Contract clause extraction that says 'not stated' instead of guessing",
        "isPrivate": bool(args.private),
        "description": description,
        "publishTime": "",
        "provenanceSources": (
            "CUAD v1 (CC BY 4.0); base model Qwen/Qwen3.5-4B; "
            "training by Adaption AutoScientist"
        ),
    }
    (out / "model-metadata.json").write_text(json.dumps(model_meta, indent=2), encoding="utf-8")

    instance_meta = {
        "ownerSlug": OWNER,
        "modelSlug": MODEL_SLUG,
        "instanceSlug": VARIATION_SLUG,
        "framework": "pyTorch",
        "overview": (
            "LoRA SFT of Qwen3.5-4B on 1,003 contract rows. Extracts 12 clauses and "
            "returns null when a clause is absent; 1.000 schema-valid on 53 held-out "
            "contracts vs 0.377 for the base model."
        ),
        "usage": (
            "Load with transformers:\n\n"
            "```python\n"
            "from transformers import AutoModelForImageTextToText, AutoTokenizer\n"
            "model = AutoModelForImageTextToText.from_pretrained("
            "'${URL}')\n"
            "tok = AutoTokenizer.from_pretrained('${URL}')\n"
            "```\n\n"
            "Send the prompt from the repo's `src/nullsafe/prompts.py` and parse the JSON "
            "object. `null` means the clause is absent from the document.\n"
        ),
        "licenseName": "Apache 2.0",
        "fineTunable": True,
        "trainingData": ["https://huggingface.co/datasets/RJaat/nullsafe-contracts"],
        "modelInstanceType": "MODEL_INSTANCE_TYPE_EXTERNAL_VARIANT",
        "baseModelInstance": "",
        "externalBaseModelUrl": "https://huggingface.co/Qwen/Qwen3.5-4B",
    }
    (out / "model-instance-metadata.json").write_text(
        json.dumps(instance_meta, indent=2), encoding="utf-8"
    )

    print(f"wrote metadata to {out}")
    print(f"  https://www.kaggle.com/models/{OWNER}/{MODEL_SLUG}/{VARIATION_SLUG}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
