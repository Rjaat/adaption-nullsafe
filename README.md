# NullSafe — contract clause extraction that refuses to guess

Submission for the **Adaptive Intelligence Challenge** (Adaption × HackCulture, 2026).

> A 4B model that extracts high-value clauses from contracts and outputs **`null`** when a
> clause is absent — instead of inventing a plausible one. Headline metric: **hallucination
> rate** and **abstention recall**, not just F1.

## Why this exists

General models are trained to always answer. On legal documents that is the wrong behaviour:
a fabricated indemnity cap or a guessed governing law is worse than saying "not stated".
NullSafe is trained on presence/absence labels plus adversarial **trap** examples, so the
model learns that a nearby mention is not the same as this contract's clause.

## What is judged (and how we hit it)

| Criterion | Our evidence |
|---|---|
| Measurable improvement over baseline | Base model vs tuned on the same held-out harness |
| Dataset quality & originality | CUAD-derived gold labels + synthetic trap negatives, documented pipeline |
| Real-world applicability | Contract review / legal ops; abstention is the core product value |
| Use of Adaptive Data / AutoScientist / Visualize | Forge + Blueprint policy, AutoScientist SFT, Visualize for data QA |
| Open release quality | Merged open weights on HF **and** Kaggle, model card, one-command eval |

## Task contract

Input: contract text (≤ ~4k tokens). Output: one JSON object with 12 fixed keys.
Each value is either:

```json
null
```
or
```json
{"text": "<verbatim span from the contract>"}
```

`null` means **the clause is not present in this document**. It never means "unknown".

## Repo layout

```text
schema/contract_clauses.json   # 12 fields + CUAD category mapping
src/nullsafe/schema.py         # load + validate outputs
src/nullsafe/scorer.py         # schema-valid, presence F1, abstention, hallucination
src/nullsafe/traps.py          # adversarial trap splits
src/nullsafe/build_dataset.py  # CUAD -> instruction rows, leak-free splits
src/nullsafe/prompts.py        # system/user prompt
scripts/baseline.py            # score any OpenAI-compatible endpoint
tests/                         # unit tests (stdlib unittest)
```

## Quick start

```bash
make test          # run the scorer/schema unit tests
make dataset CUAD=/path/to/CUAD_v1.json   # build data/ rows + splits
```

No secrets live in this repo. `.env` is gitignored; see `.env.example`.

## Status

- [x] Schema + eval harness
- [x] Dataset converter (CUAD) + trap generator
- [ ] Build ≥1,000 SFT rows, baseline the base model
- [ ] Adaption: Adaptive Data → AutoScientist SFT → Visualize
- [ ] Merge LoRA, release HF + Kaggle, submit
