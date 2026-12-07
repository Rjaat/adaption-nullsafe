---
license: cc-by-4.0
language:
- en
task_categories:
- text-generation
tags:
- contracts
- structured-extraction
- legal
- cuad
size_categories:
- 1K<n<10K
---

# NullSafe contracts — null-safe clause extraction

1,003 instruction/response rows for training a contract clause extractor that returns
`null` when a clause is absent instead of guessing.

## Source

Derived from **CUAD v1** (Contract Understanding Atticus Dataset), 510 public commercial
contracts. CUAD is licensed **CC BY 4.0**; this derivative keeps that licence. See
https://github.com/TheAtticusProject/cuad.

## Row format

```json
{
  "id": "contract-title::hash::trap",
  "instruction": "You are a contract-review assistant ... CONTRACT:\n<full text>",
  "response": "{\"parties\": {\"text\": \"...\"}, \"non_compete\": null, ...}"
}
```

The response is a 12-key JSON object. Each value is `null` (clause absent from the
document) or `{"text": "<verbatim span>"}`.

## Composition

| Type | Rows | Purpose |
|---|---|---|
| base | 403 | normal extraction |
| teaser trap | 401 | ignore a summary of an unrelated deal appended to the document |
| negation trap | 199 | treat "this Agreement contains no X" as `null` |

About 60% of the rows are traps. That is deliberate: clean contracts teach extraction,
but they do not teach a model to ignore a near-miss. The negation rows all use one
template, so the model does not learn every way a clause can be excluded. Treat that as a
known gap, not a solved problem.

## Fields

`parties`, `agreement_date`, `effective_date`, `expiration_date`, `governing_law`,
`renewal_term`, `notice_period`, `termination_for_convenience`, `cap_on_liability`,
`uncapped_liability`, `non_compete`, `anti_assignment`.

## Splits

Split by contract title so no contract appears in two splits: 403 train / 52 val /
55 test, plus 104 trap variants of the test contracts. Only the training split is
included in this upload.

## Evaluation

See the model card: https://huggingface.co/RJaat/nullsafe-qwen3.5-4b

## Citation

Hendrycks et al., *CUAD: An Expert-Annotated NLP Dataset for Legal Contract Review*,
NeurIPS 2021 Datasets & Benchmarks.
