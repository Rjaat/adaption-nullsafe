# NullSafe — evaluation report

Base model: `Qwen/Qwen3.5-4B`. Same eval file and harness for both columns.

Eval set: 53 held-out contracts (2 excluded: longer than the 65k-context endpoint
used for the first half of the base run). Trap set: 100 variants.

## Held-out contracts (n=53)

| Metric | Base | Tuned | Δ |
|---|---|---|---|
| schema_valid | 0.377 | pending | — |
| presence_f1 | 0.552 | pending | — |
| abstention_recall | 0.830 | pending | — |
| hallucination_rate | 0.170 | pending | — |
| evidence_support | 0.757 | pending | — |

## Trap variants (n=100)

| Metric | Base | Tuned | Δ |
|---|---|---|---|
| schema_valid | pending (68/100) | pending | — |
| presence_f1 | pending | pending | — |
| abstention_recall | pending | pending | — |
| hallucination_rate | pending | pending | — |
| evidence_support | pending | pending | — |

## Reading this

- `abstention_recall` = of absent clauses, how many were correctly nulled.
- `hallucination_rate` = of absent clauses, how many were wrongly filled.
- An all-null model gets a perfect hallucination rate and 0 F1; read both.
- `schema_valid` is strict: a raw string instead of `{"text": ...}` counts as invalid.
  The base model often returns raw strings, which is why its schema-valid rate is low
  while its evidence-support rate is still 0.76.
