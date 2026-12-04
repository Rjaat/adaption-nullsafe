# NullSafe — evaluation report

Base model: `Qwen/Qwen3.5-4B`. Same eval file and harness for both columns.

Eval set: 53 held-out contracts (2 excluded: longer than the 65k-context endpoint used
for the first half of the base run). Trap set: 100 variants (base run stopped at 68).

## Held-out contracts (n=53)

| Metric | Base | Tuned | Δ |
|---|---|---|---|
| schema_valid | 0.377 | pending | — |
| presence_f1 | 0.552 | pending | — |
| value_match | 0.806 | pending | — |
| abstention_recall | 0.830 | pending | — |
| hallucination_rate | 0.170 | pending | — |
| evidence_support | 0.757 | pending | — |

## Trap variants (n=100)

| Metric | Base (68/100) | Tuned | Δ |
|---|---|---|---|
| schema_valid | 0.368 | pending | — |
| presence_f1 | 0.594 | pending | — |
| value_match | 0.788 | pending | — |
| abstention_recall | 0.806 | pending | — |
| hallucination_rate | 0.194 | pending | — |
| evidence_support | 0.705 | pending | — |

## Reading this

- `schema_valid` is strict: a raw string instead of `{"text": ...}` counts as invalid.
  The base model often returns raw strings, which is why its schema-valid rate is low
  while its value-match rate is still 0.81.
- `presence_f1` only checks whether a field is filled, not whether the value is right.
  Always read it with `value_match` (span equality/containment) and `evidence_support`
  (is the span verbatim in the source?).
- `abstention_recall` = of absent clauses, how many were correctly nulled.
- `hallucination_rate` = of absent clauses, how many were wrongly filled.
- An all-null model gets a perfect hallucination rate and 0 F1; read both.

## Interpretation so far

The base model is a decent extractor with a **formatting and honesty problem**: it finds
roughly the right values (value-match 0.81) but breaks the JSON contract 62% of the time
and fills absent clauses 17% of the time. The tuned model's target is not "find more
clauses"; it is "obey the contract and abstain correctly."
