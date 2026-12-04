# SETUP — new machine

Everything below is idempotent. Target: ~10 minutes plus the CUAD download.

## 1. Prerequisites

- Python **3.11+** (tested on 3.14)
- `git`, `unzip`
- ~1.5 GB free disk (CUAD is ~115 MB compressed + extracted; generated data is ~120 MB)
- An Adaption API key (Settings → API keys)

## 2. Clone and configure

```bash
git clone <repo-url> adaption-nullsafe
cd adaption-nullsafe

cp .env.example .env
# edit .env and set ADAPTION_API_KEY=...
```

`.env` is gitignored. Never commit it.

## 3. Bootstrap

```bash
make bootstrap
```

This creates `.venv`, installs `requirements.txt`, verifies the Adaption SDK imports,
checks that `ADAPTION_API_KEY` is present, and runs the unit tests.

## 4. Rebuild the data

```bash
make dataset
```

That does three things:

1. `scripts/download_cuad.sh` — shallow-clones CUAD and unzips `data.zip`
   (skips if `data/raw/cuad/data/CUADv1.json` already exists).
2. `nullsafe.build_dataset` — 510 contracts → train/val/test + trap test split.
3. `scripts/prepare_adaption.py` — adds trap rows and writes
   `data/adaption/{train,val,pilot}.jsonl` in instruction/response format.

Expected counts: **403 / 52 / 55**, train export **1,003 rows**.

## 5. Resume Adaption

```bash
# upload (only needed on a fresh account)
python scripts/upload_dataset.py --file data/adaption/train.jsonl --name nullsafe-train-v1

# hyperparameters for any dataset id
python - <<'PY'
from adaption import Adaption
print(Adaption().autoscientist.recommend_hyperparams(
    dataset_id="bc6b9df4-2526-4e34-8fc5-9a17cae650f7",
    model="Qwen/Qwen3.5-4B",
).model_dump())
PY

# train
python scripts/train_adaption.py --dataset-id <id> --max-iterations 1

# download
python scripts/download_checkpoint.py --run-id <run-id>
```

Read `STATE.md` for the live ids before starting.

## 6. Evaluate (needs a GPU endpoint)

See `docs/EVAL.md`. Short version:

```bash
export BASELINE_BASE_URL=http://<gpu-host>:8000/v1
export BASELINE_MODEL=Qwen/Qwen3.5-4B
make baseline EVAL=data/test.jsonl
```

## 7. Verify a fresh clone

```bash
make test          # 18 tests
make status        # prints STATE.md
python -m nullsafe.build_dataset --help
```

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `ModuleNotFoundError: nullsafe` | `PYTHONPATH` not set | the Makefile exports `src`; or `export PYTHONPATH=src` |
| `column ... are not in this dataset` | raw uploads are renamed | use `original_prompt` / `original_completion` in the run's `column_mapping` |
| `Preprocessing credits ... document datasets` | asked for credits on a raw dataset | not applicable; raw uploads are passthrough |
| CUAD `data.zip` missing | partial clone | delete `data/raw/cuad` and rerun `make dataset` |
| vLLM rejects a test row | `--max-model-len` too small | raise it above ~85k, or evaluate a shorter subset |
