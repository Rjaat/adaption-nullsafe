# DATA DESIGN

## Source

[CUAD v1](https://github.com/TheAtticusProject/cuad) — 510 commercial contracts with
span annotations for 41 clause categories, including explicit `is_impossible` labels.
Licence: **CC BY 4.0** (attribution in `ATTRIBUTION.md`).

## Fields

Twelve high-value clause categories are mapped from CUAD into a fixed JSON contract
(`schema/contract_clauses.json`):

`parties`, `agreement_date`, `effective_date`, `expiration_date`, `governing_law`,
`renewal_term`, `notice_period`, `termination_for_convenience`, `cap_on_liability`,
`uncapped_liability`, `non_compete`, `anti_assignment`.

## Output contract

```json
{
  "governing_law": {"text": "the laws of the State of Delaware"},
  "cap_on_liability": null
}
```

- Every key is always present.
- `null` means **the clause is absent from the document** — never "unknown".
- A non-null value is `{"text": "<verbatim span>"}`. Paraphrases are not accepted by the
  evidence check.

## Rows

One row = one contract (full text) + 12 field decisions.

| Split | Rows | Notes |
|---|---|---|
| train | 403 | real contracts |
| val | 52 | real contracts |
| test | 55 | real contracts |
| test_traps | 104 | teaser + negation variants of test rows |

Split is by **contract title hash** (80/10/10), so no contract appears in two splits.

## Train export composition

`scripts/prepare_adaption.py` builds the 1,003-row SFT export:

| Type | Rows | What it teaches |
|---|---|---|
| base | 403 | normal extraction |
| teaser | 401 | ignore a summary of an unrelated deal appended to the document |
| negation | 199 | treat "this Agreement contains no X" as `null`, not as evidence |

## Traps

**Teaser** — append a real clause span from a *different* contract under a
"RELATED DOCUMENT SUMMARY" header. Gold labels are unchanged. A keyword-matching model
fills the field; a null-safe model does not.

**Negation** — append "For the avoidance of doubt, this Agreement does not include any
<field> provision." Gold stays `null`.

## Size and cost

| Artifact | Size | Rough tokens |
|---|---|---|
| base train (403) | ~22 MB | 5.4M |
| SFT export (1,003) | ~57 MB | ~14M |
| test (55) | ~3 MB | 0.7M |

## Known limitations

- Contracts are capped at the model's context (Qwen3.5-4B: 262k tokens); all 510 fit, but
  long rows are slow and expensive.
- CUAD is US-contract heavy; performance on other jurisdictions is unknown.
- Gold spans are CUAD's annotations, not lawyer-reviewed for this schema.
- `null` assumes the whole document is in context. Chunked inference would change the
  meaning and needs a different label policy.
- Negation rows use a single template. A clause excluded in different words can still be
  extracted; `examples/sample_negation.txt` is the concrete case.
