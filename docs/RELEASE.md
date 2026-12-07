# RELEASE — Hugging Face + Kaggle

The rules require open weights on **both** platforms, with a model card, documentation,
and reproducible results.

## 1. Download the checkpoint

```bash
make checkpoint RUN_ID=31d150c1-f60e-48b9-a0ea-a4626c609c38
```

This writes `models/<run-id>.tgz` and extracts it to `models/<run-id>/`.

Inspect what you got:

```bash
find models/<run-id> -maxdepth 2 -name "*.json" -o -name "*.safetensors" | head
```

- `adapter_config.json` present → LoRA adapter, merge it.
- no adapter config → full model, publish as-is.

## 2. Merge (if adapter)

```bash
pip install torch transformers peft huggingface_hub
python scripts/merge_lora.py \
  --checkpoint models/<run-id> \
  --base Qwen/Qwen3.5-4B \
  --out models/nullsafe-merged \
  --push-to-hub <hf-user>/nullsafe-qwen3.5-4b
```

Use `--device cuda` on a GPU box. On CPU it works but is slow.

## 3. Model card

`docs/MODEL-CARD.md` is the template. Fill the metrics from `results/REPORT.md`, then
copy it to `models/nullsafe-merged/README.md` before pushing.

## 4. Hugging Face

```bash
huggingface-cli upload <hf-user>/nullsafe-qwen3.5-4b models/nullsafe-merged . --repo-type model
huggingface-cli upload <hf-user>/nullsafe-contracts data/adaption/train.jsonl train.jsonl --repo-type dataset
```

Make the repo public. Verify by loading it in a fresh environment.

## 5. Kaggle

Kaggle needs a **dataset** (and a model page linked from it). Upload `data/adaption/`
as a private-then-public dataset, and create a Kaggle Model that points at the HF
weights. The submission form asks for the Kaggle link explicitly.

```bash
kaggle datasets create -p data/adaption --dir-mode zip
```

## 6. Release checklist

- [x] Model card filled with base vs tuned numbers
- [x] `results/REPORT.md` committed (numbers, not just code)
- [x] HF model public, loads without auth
- [x] Kaggle model/dataset public and linked
- [x] Dataset card includes CUAD attribution (CC BY 4.0)
- [x] No `.env`, no tokens, no client data in any public repo
- [x] One-command eval works from a fresh clone
- [ ] HackCulture submission submitted before 17 Dec, 11:59 PM

## 7. Do not

- Do not publish the LoRA adapter alone and call it "open weights" if the base is gated.
- Do not publish the Halo submission, its history, or any WhiteCircle credentials.
- Do not include contract text that CUAD's licence does not permit to redistribute.
  (CUAD is CC BY 4.0 — attribution required, redistribution allowed.)
