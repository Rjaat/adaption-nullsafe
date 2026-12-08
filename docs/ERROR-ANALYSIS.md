# Error analysis

Where the tuned model wins, and where it doesn't. Same 53 held-out contracts and the same
harness as `results/REPORT.md`.

## Per-field results

| Field | present / null | Base F1 | Tuned F1 | Base halluc. | Tuned halluc. |
|---|---|---|---|---|---|
| parties | 53 / 0 | 0.66 | 1.00 | — | — |
| agreement date | 48 / 5 | 0.63 | 0.95 | 0.00 | 1.00 |
| effective date | 40 / 13 | 0.61 | 0.98 | 0.23 | 0.15 |
| expiration date | 40 / 13 | 0.38 | 0.91 | 0.15 | 0.62 |
| governing law | 43 / 10 | 0.68 | 0.99 | 0.20 | 0.10 |
| renewal term | 18 / 35 | 0.40 | 0.89 | 0.17 | 0.06 |
| notice period | 12 / 41 | 0.23 | 0.85 | 0.27 | 0.07 |
| termination for convenience | 23 / 30 | 0.53 | 0.89 | 0.17 | 0.07 |
| cap on liability | 29 / 24 | 0.41 | 0.88 | 0.08 | 0.00 |
| uncapped liability | 11 / 42 | 0.40 | 0.83 | 0.12 | 0.07 |
| non compete | 7 / 46 | 0.42 | 0.57 | 0.17 | 0.07 |
| anti assignment | 36 / 17 | 0.68 | 1.00 | 0.18 | 0.00 |

Two rows get worse: `expiration_date` hallucination (0.15 → 0.62) and `agreement_date`
(0.00 → 1.00, on five null rows). `non_compete` barely moves (0.42 → 0.57).

## Pattern 1: term and termination language read as an expiration date

13 held-out contracts have no annotated expiration date. The tuned model fills 8 of them.
The spans are not random; they are termination clauses:

> "This Agreement shall automatically terminate if Broker Dealer voluntarily or
> involuntarily ceases to be ... a member in good standing."

> "Either Party may terminate this Agreement at any time prior to delivery of the Product."

> "for a period of 2 years after the Effective Date, it will not, directly or indirectly ..."

A termination trigger and a term length are related to when an agreement ends, but they are
not an expiration date. The base model was conservative here; the tuned model is more
willing to answer, and pays for it.

## Pattern 2: the signature or filing date becomes the agreement date

Five held-out contracts have no annotated agreement date. The tuned model fills all five,
usually with a date from the filing header:

- `PelicanDeliversInc ... 2020-02-11` → `"2/11/2020"`
- `LejuHoldingsLtd ... 2014-01-21` → `"1/21/2014"`
- `NETZEEINC ... 2002-11-14` → `"MARCH 1, 2001"`

One is a formula rather than a date: `"the latest of (a) the date of the last signature of
this Agreement, or (b) if a HSR filing ..."`.

Some of this is a label-definition gap. CUAD marks the *agreement date* absent; a reader
can still find a date in the document and reasonably call it the signing date. A strict
hallucination metric calls it wrong. A user might call it useful. That ambiguity is exactly
why the output should be reviewed rather than trusted blindly.

## Pattern 3: non-compete is the weakest field

Only 7 of 53 contracts have an annotated non-compete clause, so F1 is volatile. The tuned
model misses some present clauses:

- ENERGOUS: gold begins `"Until expiration or earlier termination ... DIALOG agrees that it
  ... will not ..."` → predicted `null`.
- GSVINC: gold begins `"Excite will in 'good faith' ensure Client ..."` → predicted `null`.
- Aimmune: predicted a different span from the same clause.

It also has the negation problem from `docs/DEMO.md`: an exclusion phrased in unusual words
can be returned as the clause itself, and the same wording has produced both answers across
runs (one run `null`, another the quoted sentence).

## One concrete before/after

Contract: `OPTIMIZEDTRANSPORTATIONMANAGEMENT, INC ... DISTRIBUTOR AGREEMENT`
Field: `notice_period`, which in CUAD means *notice period to terminate renewal*.

The contract says:

> TERMINATION: ... either ITS or COMWARE shall have the right to terminate this Agreement
> with 30 days written notice from the other party, for any reason whatsoever.

CUAD marks `notice_period` absent, because this is a termination notice, not a renewal
notice. The base model returns:

```json
{"text": "30 days written notice from the other party"}
```

The tuned model returns `null`.

That is the behaviour the project is about. The base found a real sentence and attached it
to the wrong field. The tuned model recognised that the field, as defined, is not present.
No formatting trick, no invented text — just the right decision about absence.

## What this means

The aggregate improvement is real: the model finds far more clauses and breaks the JSON
contract far less often. But it is not uniformly better, and the weak spots are legible:

- Date fields need hard negatives that distinguish an expiration date from a termination
  right, and an agreement date from a filing or signature date.
- `non_compete` needs more than 7 positive examples and more varied negation phrasing.
- A production version should attach a confidence or "needs review" flag to the ambiguous
  fields instead of presenting every span as equally certain.

These are dataset problems, not architecture problems, which is the useful part: the next
iteration starts with better labels, not a bigger model.
