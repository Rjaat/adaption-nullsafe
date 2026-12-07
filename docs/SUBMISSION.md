# HackCulture submission — draft

Paste this into the submission form (10–17 Dec window). Keep it under the form limits.

## Title

**NullSafe — a contract reviewer that says "not stated" instead of guessing**

## One-line pitch

A 4B model that extracts 12 contract clauses and outputs `null` when a clause is absent,
trained to be measured on hallucination rate rather than recall alone.

## Problem

Extraction models are optimised to always answer. In contract review a fabricated
indemnity cap or a guessed governing law is a liability. Teams need a model that
distinguishes "absent" from "present", and a way to measure that.

## Approach

1. **Dataset** — 510 CUAD contracts mapped to a 12-field JSON contract. Absence is a
   first-class label. Added 600 adversarial variants: unrelated-deal teasers and explicit
   negations, so the model learns that a nearby mention is not this contract's clause.
2. **Adaptive Data** — column mapping, policy rules ("never fabricate; null for absent;
   evidence must be verbatim"), data QA.
3. **AutoScientist** — SFT on `Qwen/Qwen3.5-4B`, LoRA r=16, 1 epoch, lr 5e-5.
4. **Visualize** — null-rate per field, class balance, duplicate inspection.
5. **Release** — merged weights on Hugging Face and Kaggle, model card, one-command eval.

## Results

| Metric | Base Qwen3.5-4B | NullSafe | Δ |
|---|---|---|---|
| schema_valid | 0.377 | **1.000** | +0.623 |
| presence_f1 | 0.552 | **0.939** | +0.387 |
| abstention_recall | 0.830 | **0.895** | +0.065 |
| hallucination_rate | 0.170 | **0.105** | −0.065 |
| trap hallucination_rate | 0.194 | **0.108** | −0.086 |

## Links

- Hugging Face model: https://huggingface.co/RJaat/nullsafe-qwen3.5-4b
- Kaggle model: https://www.kaggle.com/models/meraaz/nullsafe-qwen3-5-4b/PyTorch/pytorch
- Dataset: https://huggingface.co/datasets/RJaat/nullsafe-contracts
- Code: https://github.com/Rjaat/adaption-nullsafe
- Writeup: https://huggingface.co/RJaat/nullsafe-qwen3.5-4b

## Why it matters

Contract review is a real workflow with a real failure mode: confident fabrication. A
small, open, locally-servable model that abstains is cheaper and safer than a large API
model that always answers. The same pattern transfers to invoices, insurance, and
compliance review.

## Reproduction

`make bootstrap && make dataset` then the eval command in the README. All splits,
traps, and scoring code are in the repo.
