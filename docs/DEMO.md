# DEMO — 60 seconds

## Run it

```bash
python scripts/infer.py \
  --base-url http://localhost:8000/v1 \
  --model RJaat/nullsafe-qwen3.5-4b \
  --contract examples/sample_contract.txt
```

Fully local (needs the 9 GB model):

```bash
pip install torch transformers
python scripts/infer.py --offline --contract examples/sample_contract.txt
```

## The clean case

`examples/sample_contract.txt` is an NDA with no non-compete section and no liability
cap. Verified on the released HF weights:

```json
{
  "parties": {"text": "Blue Harbor"},
  "agreement_date": {"text": "March 3, 2025"},
  "effective_date": {"text": "March 3, 2025"},
  "governing_law": {"text": "This Agreement is governed by the laws of the State of Delaware ..."},
  "non_compete": null,
  "cap_on_liability": null,
  "uncapped_liability": null,
  "anti_assignment": {"text": "Neither party may assign this Agreement ..."}
}
```

Two things to notice, and one of them is a miss:

- The absent fields come back `null`. That is the point of the model.
- `parties` only returned "Blue Harbor", not both parties. The extractor is not perfect.

## The hard case

`examples/sample_negation.txt` keeps the same contract but adds:

> Nothing in this Agreement restricts either party from competing with the other, and no
> non-compete obligation is created.

On the released weights this returned `"non_compete": null`. Good. But an earlier run
with a near-identical contract returned the sentence itself as the clause. The model can
pick up surface cues instead of reading the negation.

So treat explicit exclusions as **unreliable**, not solved. The training traps use a
single "this Agreement does not include any X provision" template, and that is not enough
to generalise.

## Spoken script (60 s)

> Most extraction models are trained to always answer. In contract review that's the wrong
> failure. A fabricated liability cap is worse than "not stated".
>
> NullSafe is a 4B model fine-tuned on 1,003 contract rows. It returns a fixed JSON object,
> and `null` when a clause isn't there.
>
> Here is an NDA with no non-compete and no liability cap. Both come back null. The same
> contract with one party's name missing shows the limit: it gets the absent fields right
> and still misses a party.
>
> On 53 held-out contracts, schema-validity went from 0.38 to 1.00 and hallucination on
> absent clauses dropped from 17% to 10.5%, while finding more clauses.
>
> The honest caveat is negation. If a contract says a clause is excluded, the model is not
> reliable yet. That is the next thing I'd fix.

## Assets to capture

1. Terminal running the command (one JSON object, `non_compete: null` visible).
2. `results/REPORT.md` table.
3. Hugging Face model page.
