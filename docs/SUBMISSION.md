# HackCulture submission

Paste this into the form. Written in first person because the entry is individual; if
the form prefers third person, swap "I" for "the project".

## Title

**NullSafe — a contract reviewer that says "not stated" instead of guessing**

## One-line pitch

A 4B model that extracts 12 contract clauses and returns `null` when a clause is absent,
trained and measured on abstention rather than recall alone.

## Description

I built NullSafe because extraction demos share one failure: ask for a clause that isn't
in the document, and the model invents something plausible. In a demo that's annoying.
In contract review it's a liability. A made-up indemnity cap is worse than "not stated".

NullSafe takes a contract and returns a fixed JSON object with 12 fields. Each value is
either `null` (the clause is not in the document) or a verbatim span from the contract.
It is Qwen3.5-4B fine-tuned on 1,003 rows, and about 60% of those rows are adversarial
variants built to punish keyword matching.

An NDA that never mentions a non-compete should return `"non_compete": null`. So should a
contract with no liability cap. The model is not perfect at this: a clause excluded in
unusual phrasing can still be extracted, and the same wording has produced different
answers across runs. That instability is the first thing I want to fix. On the held-out
set, though, it abstains much more reliably than the base model.

Data: 510 CUAD contracts, split by contract title so nothing leaks across train and test.
Traps: 600 extra rows. Teaser rows append a summary of an unrelated deal; negation rows
state that a clause is absent. I uploaded the 1,003 instruction/response rows to Adaption
as a raw dataset (prompt/completion column mapping) and trained with AutoScientist SFT on
`Qwen/Qwen3.5-4B` (LoRA r=16, one epoch, lr 5e-5). Evaluation: one harness for base and
tuned, on 53 held-out contracts plus 100 trap variants.

The "never fabricate; null for absent; evidence must be verbatim" rules are in the system
prompt, not in a post-hoc filter. Visualize Collections was not available on my account
during the build, so the dataset null-rate chart is in the repository instead.

## Results

| Metric | Base Qwen3.5-4B | NullSafe |
|---|---|---|
| schema_valid | 0.377 | **1.000** |
| presence_f1 | 0.552 | **0.939** |
| abstention_recall | 0.830 | **0.895** |
| hallucination_rate | 0.170 | **0.105** |
| trap hallucination_rate | 0.194 | **0.108** |

The model finds more clauses and fabricates fewer of them. The one number that drops is
value match (0.806 → 0.765), because the base model fills fewer fields and only the easy
ones. The tuned model answers 94% of present clauses and is still 98% verbatim-supported.

Trap numbers use the 68 rows both runs completed. On all 100 traps the tuned model is
0.980 schema-valid with 0.100 hallucination.

## What I'd do next

- Field-specific hard negatives. The error analysis shows expiration dates confused with
  termination clauses, and signature dates confused with agreement dates.
- More varied negation phrasings, plus a stability check. The current trap set uses one
  template, and the model has returned both `null` and the quoted sentence for
  near-identical inputs.
- Chunked inference for contracts that run past the context window.
- A small human-reviewed eval set. CUAD annotations are useful but they are not lawyer
  review.

## Links

- Hugging Face model: https://huggingface.co/RJaat/nullsafe-qwen3.5-4b
- Hugging Face dataset: https://huggingface.co/datasets/RJaat/nullsafe-contracts
- Kaggle model: https://www.kaggle.com/models/meraaz/nullsafe-qwen3-5-4b
- Code: https://github.com/Rjaat/adaption-nullsafe
- Evaluation report: https://github.com/Rjaat/adaption-nullsafe/blob/main/results/REPORT.md
- Error analysis: https://github.com/Rjaat/adaption-nullsafe/blob/main/docs/ERROR-ANALYSIS.md
- Visualize: null-rate chart, `results/charts/field_null_rates.png` (Collections was not available on the account during the build)

## Reproduction

`make bootstrap && make dataset`, then the eval command in the README. Splits, traps,
and scoring code are all in the repo.
