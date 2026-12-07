---
base_model: Qwen/Qwen3.5-4B
library_name: transformers
license: apache-2.0
language:
- en
tags:
- contract-analysis
- structured-extraction
- lora
- qwen
- legal
datasets:
- RJaat/nullsafe-contracts
pipeline_tag: image-text-to-text
---

# NullSafe Qwen3.5-4B

> Fill the bracketed fields after the first successful run. This file is the source for
> the Hugging Face and Kaggle model cards.

## Model details

- **Base model:** `Qwen/Qwen3.5-4B`
- **Fine-tuning:** LoRA (r=16, alpha=32, all-linear), SFT via Adaption AutoScientist
- **Language:** English
- **Task:** extract 12 contract clauses; output `null` when a clause is absent
- **Input limit:** 131,072 tokens (vLLM serving limit used for evaluation)
- **Release:** https://huggingface.co/RJaat/nullsafe-qwen3.5-4b · https://www.kaggle.com/models/meraaz/nullsafe-qwen3-5-4b/PyTorch/pytorch

## Intended use

Contract review assistance: given a contract, return a fixed-key JSON object with
verbatim evidence for each clause that is present. The model is designed to **abstain**
rather than guess.

**Not for:** legal advice, jurisdiction-specific compliance decisions, or documents
outside the training distribution without human review.

## Output contract

```json
{
  "parties": {"text": "..."},
  "governing_law": null
}
```

`null` means the clause is absent from the provided document. It does not mean
"unknown".

## Training data

- Derived from CUAD v1 (CC BY 4.0), 510 contracts.
- 1,003 SFT rows: 403 base, 401 teaser traps, 199 negation traps.
- See `docs/DATA-DESIGN.md`.

## Evaluation

Same harness for base and tuned (`scripts/baseline.py`), on 55 held-out contracts plus
104 trap variants.

| Metric | Base | Tuned | Δ |
|---|---|---|---|
| schema_valid | 0.377 | **1.000** | +0.623 |
| presence_f1 | 0.552 | **0.939** | +0.387 |
| value_match | 0.806 | 0.765 | −0.041 |
| abstention_recall | 0.830 | **0.895** | +0.065 |
| hallucination_rate | 0.170 | **0.105** | −0.065 |
| evidence_support | 0.757 | **0.984** | +0.227 |
| trap hallucination_rate | 0.194 | **0.108** | −0.086 |

## Limitations

- US-style commercial contracts; other jurisdictions untested.
- Whole-document context required; chunked input changes what `null` means.
- CUAD annotations are not a substitute for lawyer review.
- Long documents are expensive to serve.

## Reproduction

```bash
make bootstrap
make dataset
python scripts/baseline.py --eval data/test.jsonl --out data/preds_tuned.jsonl
```

## Citation / attribution

See `ATTRIBUTION.md`.
