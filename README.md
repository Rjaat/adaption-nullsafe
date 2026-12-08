# NullSafe

Contract clause extraction that returns `null` when a clause is absent, instead of
guessing.

Most extraction models are trained to always answer. Ask one for a clause that isn't in
the document and it will often invent something plausible. On a contract that is the
wrong failure: a made-up liability cap is worse than "not stated".

NullSafe is a 4B model that pulls 12 clauses out of a contract into a fixed JSON object.
Every value is either `null` (the clause is not in the document) or a verbatim span from
the contract. It was fine-tuned on 1,003 rows; about 60% of them are adversarial variants
built to punish keyword matching.

## Results

53 held-out contracts, same harness for both columns:

| Metric | Base Qwen3.5-4B | NullSafe |
|---|---|---|
| schema_valid | 0.377 | **1.000** |
| presence_f1 | 0.552 | **0.939** |
| value_match | 0.806 | 0.765 |
| abstention_recall | 0.830 | **0.895** |
| hallucination_rate | 0.170 | **0.105** |
| evidence_support | 0.757 | **0.984** |

The one number that goes down is value match. The base model fills fewer fields, so it
only answers the easy ones. The tuned model answers 94% of present clauses and is still
98% verbatim-supported.

Trap variants (68 rows both runs completed): schema 0.368 → **0.985**, hallucination
0.194 → **0.108**. On all 100 traps the tuned model is 0.980 schema-valid with 0.100
hallucination.

## Try it

```bash
python scripts/infer.py \
  --base-url http://localhost:8000/v1 \
  --model RJaat/nullsafe-qwen3.5-4b \
  --contract examples/sample_contract.txt
```

The sample NDA never mentions a non-compete and never states a liability cap, so both
fields should come back `null`. `examples/sample_negation.txt` tries the harder version,
where the contract explicitly excludes a non-compete in different words. That one is
still a weak spot; `docs/DEMO.md` shows both results.

## How it was built

**Data.** 510 contracts from [CUAD v1](https://github.com/TheAtticusProject/cuad), mapped
to 12 fields and split by contract title so no contract appears in two splits. The split
is 403 train / 52 val / 55 test.

**Traps.** Real contracts don't teach a model to ignore near-misses, so I added 600
variants. Teaser rows append a summary of an unrelated deal; negation rows state that a
clause is absent ("this Agreement contains no non-compete"). Gold labels stay the same,
which makes the model learn that a nearby mention is not this contract's clause.

**Training.** The 1,003 rows were uploaded to Adaption as a raw prompt/completion dataset,
then AutoScientist ran SFT on `Qwen/Qwen3.5-4B`: LoRA r=16, one epoch, lr 5e-5. The "never
fabricate; null for absent; evidence must be verbatim" rules live in the system prompt, not
in a post-hoc filter. Visualize Collections was not available on the account during the
build; the null-rate chart is in `results/charts/field_null_rates.png`.

**Evaluation.** `scripts/baseline.py` scores any OpenAI-compatible endpoint on the same
files. Presence F1 on its own is easy to game, so the report also tracks abstention
recall, hallucination rate, verbatim support, and a lenient span match.

## Reproducing

```bash
cp .env.example .env        # add ADAPTION_API_KEY
make bootstrap              # venv + deps + tests
make dataset                # CUAD -> splits -> 1,003-row SFT export
make test
```

The exact run and dataset IDs from the submitted model are in `STATE.md`. `SETUP.md`
covers a fresh machine, including the Adaption upload/train commands.

## Links

- Model: https://huggingface.co/RJaat/nullsafe-qwen3.5-4b
- Dataset: https://huggingface.co/datasets/RJaat/nullsafe-contracts
- Kaggle: https://www.kaggle.com/models/meraaz/nullsafe-qwen3-5-4b
- Evaluation report: [`results/REPORT.md`](results/REPORT.md)
- Error analysis: [`docs/ERROR-ANALYSIS.md`](docs/ERROR-ANALYSIS.md)
- Visualize storyboard: [`docs/COLLECTION.md`](docs/COLLECTION.md)

## Repo layout

```text
schema/contract_clauses.json  12 fields + CUAD category map
src/nullsafe/
  schema.py                   output validation
  prompts.py                  system prompt, flat instruction
  scorer.py                   presence F1, abstention, hallucination, evidence
  traps.py                    teaser + negation generators
  build_dataset.py            CUAD -> rows, leak-free splits
scripts/                      data build, upload, train, eval, merge, infer
examples/sample_contract.txt  demo contract with two traps
docs/                         data design, runbooks, model/submission drafts
tests/                        20 unit tests
```

## Limitations

- CUAD is US commercial contracts. Other jurisdictions are untested.
- The task assumes the whole document fits in context. Chunking changes what `null`
  means.
- The annotations come from CUAD, not from a lawyer reviewing this schema.
- Long contracts are expensive to serve, and the model is not legal advice.

## Attribution

Data derived from CUAD v1 (CC BY 4.0). Details in `ATTRIBUTION.md`.
