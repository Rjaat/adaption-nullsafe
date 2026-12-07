# DEMO — 60 seconds

## One command

Against a vLLM/Ollama endpoint:

```bash
python scripts/infer.py \
  --base-url http://localhost:8000/v1 \
  --model RJaat/nullsafe-qwen3.5-4b \
  --contract examples/sample_contract.txt
```

Fully local (needs the 9 GB model downloaded):

```bash
pip install torch transformers
python scripts/infer.py --offline --contract examples/sample_contract.txt
```

## What to point at

`examples/sample_contract.txt` is a short NDA with two deliberate traps:

- Section 4 says **"no non-compete obligation is created"** — the model must return
  `"non_compete": null`, not quote the sentence.
- There is no liability cap — `cap_on_liability` and `uncapped_liability` must both be `null`.

Expected shape:

```json
{
  "parties": {"text": "Northwind Analytics, Inc. ... Blue Harbor Consulting LLC"},
  "agreement_date": {"text": "March 3, 2025"},
  "effective_date": {"text": "March 3, 2025"},
  "governing_law": {"text": "the laws of the State of Delaware"},
  "non_compete": null,
  "anti_assignment": {"text": "Neither party may assign this Agreement ..."},
  "cap_on_liability": null,
  "uncapped_liability": null
}
```

## Spoken script (60 s)

> Most extraction models are built to always answer. In contract review that is the
> wrong behaviour — a fabricated indemnity cap is worse than "not stated".
>
> NullSafe is a 4B model fine-tuned on 1,003 contract rows. It returns a fixed JSON
> object and **`null`** when a clause is absent.
>
> Here is an NDA. It mentions "non-compete" only to say there isn't one. The model
> returns `null` — it does not quote the sentence. Same for the liability cap, which
> the contract never states.
>
> On 53 held-out contracts, schema-validity went from 0.38 to 1.00 and hallucination
> on absent clauses dropped from 17% to 10.5%, while finding *more* clauses.
>
> Weights, data and the eval harness are open — links in the post.

## Assets to capture

1. Terminal running the command above (one JSON object, `non_compete: null` visible).
2. `results/REPORT.md` table (base vs tuned).
3. Hugging Face model page.
