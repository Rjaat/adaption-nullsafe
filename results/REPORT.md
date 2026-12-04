# NullSafe — evaluation report

Base model: `Qwen/Qwen3.5-4B`. Tuned: same model + LoRA adapter from AutoScientist SFT
(r=16, 1 epoch, 1,003 rows). Same harness, same files, thinking disabled for both.

## Held-out contracts (n=53)

| Metric | Base | Tuned | Δ |
|---|---|---|---|
| schema_valid | 0.377 | **1.000** | +0.623 |
| presence_f1 | 0.552 | **0.939** | +0.387 |
| value_match | 0.806 | 0.765 | −0.041 |
| abstention_recall | 0.830 | **0.895** | +0.065 |
| hallucination_rate | 0.170 | **0.105** | −0.065 |
| evidence_support | 0.757 | **0.984** | +0.227 |

## Trap variants (n=68, identical ids for both columns)

| Metric | Base | Tuned | Δ |
|---|---|---|---|
| schema_valid | 0.368 | **0.985** | +0.617 |
| presence_f1 | 0.594 | **0.931** | +0.337 |
| value_match | 0.788 | 0.761 | −0.027 |
| abstention_recall | 0.806 | **0.892** | +0.086 |
| hallucination_rate | 0.194 | **0.108** | −0.086 |
| evidence_support | 0.705 | **0.985** | +0.280 |

Tuned on the full 100 traps: schema 0.980 · F1 0.930 · value_match 0.762 · abstention
0.900 · hallucination 0.100 · evidence 0.987.

## Why value_match dips slightly

The base model fills far fewer fields (presence F1 0.55 vs 0.94), so the subset it does
fill is the easy one. The tuned model answers 94% of present clauses, including the harder
ones, so its average span quality is diluted. It is still 98% verbatim-supported. This is a
precision/recall trade, not a regression.

## Interpretation

The base model is a capable extractor with a **contract and honesty problem**: when it
fills a field the value is usually right (0.81 value match), but it breaks the JSON format
62% of the time and fills absent clauses 17% of the time.

The tuned model fixes the two things the product actually needs:

- **Format compliance:** 0.377 → 1.000 schema-valid.
- **Abstention:** hallucination 0.170 → 0.105, with *more* clauses found (F1 0.552 → 0.939).

Trap variants confirm the behaviour is not a formatting trick: with distractor text
appended, schema stays at 0.985 and hallucination stays at ~0.11.

## Caveats

- 2 held-out contracts were excluded (>65k context on the endpoint used for the first half
  of the base run); the same 53 are used for both columns.
- Trap comparison uses the 68 ids both runs completed; the tuned full-100 numbers are above.
- `value_match` is lenient (normalized containment), not exact human judgment.
- CUAD annotations are the gold standard here; they are not lawyer-reviewed for this schema.
