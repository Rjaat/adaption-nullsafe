# data/

Generated artifacts land here and are **gitignored** (except this file).

```text
train.jsonl        instruction rows used for SFT
val.jsonl          dev rows
test.jsonl         held-out rows (real contracts)
test_traps.jsonl   held-out rows with adversarial distractor/negation text
stats.json         row counts + per-field present/null rates
preds_*.jsonl      model outputs
*.report.json      scores
```

Row shape:

```json
{
  "id": "contract-title::hash",
  "title": "contract-title",
  "source": "<full contract text>",
  "gold": {
    "parties": {"text": "Acme Inc and Beta LLC"},
    "non_compete": null
  }
}
```

Regenerate with:

```bash
CUAD=/path/to/CUAD_v1.json make dataset
```

CUAD v1: <https://github.com/TheAtticusProject/cuad> (CC BY 4.0).
