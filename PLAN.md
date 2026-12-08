# PLAN — NullSafe, Adaptive Intelligence Challenge

**Event:** Adaption × HackCulture, online, individual.
**Submission window:** 10–17 Dec 2026. **Judging:** 18–19 Dec. **Winners:** 21 Dec.
**Base model:** `Qwen/Qwen3.5-4B` (LoRA SFT, min 1,000 rows).
**Credits:** 1,000 + 250; no top-ups.

---

## 1. Thesis

Extraction models are optimised for recall and therefore hallucinate. In contract review,
a fabricated clause is a liability. We train a small model to **abstain**, and we make
abstention the headline metric. That is a defensible, measurable, domain-specific win.

**One-line pitch:** *"A 4B contract reviewer that says 'not stated' instead of guessing —
and we measure how often it refuses."*

## 2. Task definition (frozen for v1)

- 12 clause fields (see `schema/contract_clauses.json`).
- Output: fixed-key JSON; each value `null` or `{"text": "<verbatim span>"}`.
- `null` = clause not present in the document (not "unknown").
- Documents capped at ~4k tokens so absence is meaningful, not an artefact of truncation.

## 3. Metrics

| Metric | Definition | Why |
|---|---|---|
| `schema_valid` | Output parses and matches the field contract | Deployability |
| `presence_f1` | Micro F1 over non-null fields | Core extraction quality |
| `abstention_recall` | Of gold-null fields, fraction predicted null | Does it refuse? |
| `hallucination_rate` | Of gold-null fields, fraction predicted present | The product risk |
| `evidence_support` | Predicted spans that are verbatim in the source | No paraphrase drift |
| `general_ability` | Small held-out general-instruct set | No catastrophic forgetting |

Baseline the base model **before** training, on the exact same harness.

## 4. Data plan

1. **Source:** CUAD v1 (public). Filter to contracts ≤ ~16k characters so the full document
   fits the task window and "absent" is real.
2. **Labels:** one row per contract; 12 fields from CUAD annotations; `is_impossible` → `null`.
3. **Leak-free splits:** group by contract title; hash-based 80/10/10. No contract in two splits.
4. **Traps (eval + a slice of train):**
   - *Teaser trap*: unrelated summary of another deal appended to the document; gold unchanged.
   - *Negation trap*: explicit "this Agreement contains no …" sentence; gold stays `null`.
5. **Scale-up:** if CUAD-filtered rows < 1,000, use Adaption **Invent**/**Expand** to reach
   the minimum, keeping held-out real rows untouched.
6. **Release:** dataset card + the exact converter command.

## 5. Adaption pipeline

1. **Adaptive Data (Forge):** upload train JSONL, map columns to instruction/response.
2. **Blueprint:** policy rules = "never fabricate; use null for absent; evidence must be verbatim".
3. **AutoScientist:** SFT on `Qwen/Qwen3.5-4B`, `lora_r` 16–32; let it pick batch size.
4. **Visualize:** QA the data (class balance, null rate per field, duplicate detection).
   *Not available on the account during the build; equivalent charts are in
   `results/charts/`.*
5. **Export:** download adapter, merge into base, push merged weights.

## 6. Timeline

| Dates | Phase | Output |
|---|---|---|
| Dec 4–5 | Harness | schema, scorer, tests green |
| Dec 5–7 | Build data | CUAD rows + splits + traps |
| Dec 7–9 | Baseline | base-model numbers on test split |
| Dec 10–12 | Adaption run | SFT job, first tuned numbers |
| Dec 12–14 | Iterate | fix weak fields, rerun if credits allow |
| Dec 15–16 | Release | merged model, model card, HF + Kaggle |
| Dec 17 | Submit | HackCulture submission before 11:59 PM |

## 7. Risks

- **Credits.** Unknown burn for a 4B SFT run. Mitigation: one small pilot run first; check
  preprocessing credit quote before adapting the full set.
- **Rows.** CUAD after filtering may be under 1,000. Mitigation: Invent/Expand, or relax the
  length cap and frame the task per-section.
- **Abstention gaming.** A model that outputs all-null scores perfect `hallucination_rate`
  but useless `presence_f1`. Always report both; add an F1 floor to any "win" claim.
- **Originality.** Must be new work for this hackathon. Start from a clean history; do
  not reuse code or data from another project. This repo starts with a clean history and no secrets.
- **Individual rule.** One person registers and submits. Team help is fine; the entry is one
  person's.

## 8. Definition of done

- [ ] Test split scored for base and tuned, same harness, numbers in `results/`.
- [ ] Model card states base model, data, metrics, limitations (esp. 4k-token window).
- [ ] Merged weights on HF **and** Kaggle; dataset public.
- [ ] Reproduction: `make dataset` + `make eval` documented in the model card.
