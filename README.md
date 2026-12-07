# NullSafe

> A contract reviewer that says **"not stated"** instead of guessing.

Submission for the **Adaptive Intelligence Challenge** (Adaption × HackCulture, 2026).

A 4B model extracts 12 high-value clauses from a contract and returns `null` when a
clause is absent. We measure **hallucination rate** and **abstention recall**, not just
F1, because in contract review a fabricated clause is worse than a missing one.

**Start here → [`STATE.md`](STATE.md)** (live phase, IDs, next action).
**New machine → [`SETUP.md`](SETUP.md)**.

---

## Status

| | |
|---|---|
| Phase | released on HF + Kaggle |
| HF model | https://huggingface.co/RJaat/nullsafe-qwen3.5-4b |
| HF dataset | https://huggingface.co/datasets/RJaat/nullsafe-contracts |
| Kaggle model | https://www.kaggle.com/models/meraaz/nullsafe-qwen3-5-4b/PyTorch/pytorch |
| Result | schema 0.377 → **1.000**, F1 0.552 → **0.939**, hallucination 0.170 → **0.105** |
| Submission window | 10–17 Dec 2026 |

## Try it

```bash
python scripts/infer.py \
  --base-url http://localhost:8000/v1 \
  --model RJaat/nullsafe-qwen3.5-4b \
  --contract examples/sample_contract.txt
```

`examples/sample_contract.txt` contains two deliberate traps: a sentence that says
there is **no** non-compete, and no liability cap. Both must come back `null`.
See [`docs/DEMO.md`](docs/DEMO.md) for the 60-second walkthrough.

## Resume on any machine

```bash
git clone <repo-url> adaption-nullsafe && cd adaption-nullsafe
cp .env.example .env        # add ADAPTION_API_KEY
make bootstrap              # venv + deps + tests
make dataset                # CUAD -> splits -> 1,003-row SFT export
make status                 # prints STATE.md
```

Then do the first unchecked item in `STATE.md`.

## Pipeline

```text
CUAD v1 (510 contracts)
   │  build_dataset.py        map 41 categories -> 12 fields, split by contract
   ▼
403 train / 52 val / 55 test  (+ 104 trap rows in test)
   │  prepare_adaption.py     add 401 teaser + 199 negation traps
   ▼
1,003 instruction/response rows
   │  upload_dataset.py       raw dataset on Adaption
   ▼
AutoScientist SFT (Qwen3.5-4B, LoRA r16)
   │  download_checkpoint.py
   ▼
merged weights -> Hugging Face + Kaggle
   │  baseline.py             same harness for base and tuned
   ▼
results/REPORT.md
```

## Repository map

```text
README.md                     you are here
STATE.md                      live state — read after cloning
SETUP.md                      new-machine setup + troubleshooting
PLAN.md                       scope, metrics, timeline, risks
ATTRIBUTION.md                CUAD licence + citations

schema/contract_clauses.json  12 fields + CUAD category map
src/nullsafe/
  schema.py                   output validation
  prompts.py                  system prompt, flat instruction
  scorer.py                   presence F1, abstention, hallucination, evidence
  traps.py                    teaser + negation generators
  build_dataset.py            CUAD -> rows, leak-free splits
scripts/
  bootstrap.sh                idempotent env setup
  download_cuad.sh            fetch + extract CUAD
  prepare_adaption.py         build the SFT export
  upload_dataset.py           raw upload to Adaption
  train_adaption.py           launch + poll AutoScientist
  download_checkpoint.py      fetch the best checkpoint
  baseline.py                 score any OpenAI-compatible endpoint
  make_report.py              results/REPORT.md from scorer output
  merge_lora.py               merge adapter -> full weights (GPU)
  infer.py                    run one contract (local or endpoint)
modal_app.py                  serve base/tuned Qwen3.5-4B on Modal
modal_merge.py                merge + push to Hugging Face on Modal
examples/sample_contract.txt  demo contract with two traps
tests/test_nullsafe.py        20 unit tests

docs/
  DATA-DESIGN.md              labels, splits, traps, limitations
  RUNBOOK-ADAPTION.md         exact API steps + gotchas
  EVAL.md                     how to serve a model and score it
  MODEL-CARD.md               release template
  SUBMISSION.md               HackCulture form draft
  DEMO.md                     60-second demo script
  SOCIAL.md                   X / LinkedIn launch posts
results/                      reports and predictions (gitignored except README)
data/                         generated data (gitignored)
```

## Commands

| Command | Does |
|---|---|
| `make bootstrap` | venv, deps, `.env` check, tests |
| `make status` | prints `STATE.md` |
| `make test` | 20 unit tests |
| `make dataset` | CUAD + splits + SFT export |
| `make upload FILE=... NAME=...` | raw dataset to Adaption |
| `make train DATASET_ID=... [ITERS=1]` | AutoScientist run |
| `make checkpoint RUN_ID=...` | download + extract best checkpoint |
| `make baseline EVAL=data/test.jsonl` | score a model endpoint |

## Evaluation

Base and tuned are scored with the **same** file and harness:

```bash
export BASELINE_BASE_URL=http://<gpu-host>:8000/v1
export BASELINE_MODEL=Qwen/Qwen3.5-4B
python scripts/baseline.py --eval data/test.jsonl --out data/preds_base.jsonl
python scripts/baseline.py --eval data/test_traps.jsonl --out data/preds_base_traps.jsonl
```

See `docs/EVAL.md`. No GPU on the dev workstation; a reachable vLLM URL is enough
(never share SSH credentials).

## Rules that shape this repo

- HackCulture entry is **individual**; one person registers and submits.
- Work must be **original and created for this challenge** — this repo does not reuse the
  Halo submission or its history.
- The final model must be **open weights on both Hugging Face and Kaggle**, with a model
  card and reproducible results.
- No secrets in git. `.env` is ignored; see `.env.example`.

## Attribution

Data derived from CUAD v1 (CC BY 4.0). See [`ATTRIBUTION.md`](ATTRIBUTION.md).
