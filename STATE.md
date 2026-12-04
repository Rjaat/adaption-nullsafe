# STATE — resume here

> **Protocol:** read this file, do the first unchecked item under *Next actions*, then update
> this file and commit. Keep it short and current. This is the only file you need to read
> after cloning on a new machine.

**Last updated:** 2026-12-04 (session 1 — harness + dataset + first training run)
**Current phase:** Phase 2 — first AutoScientist run
**Overall status:** 🟡 Training run `31d150c1` is `running` (0/1 iterations).

## Key IDs

| Item | Value |
|---|---|
| Adaption model | `Qwen/Qwen3.5-4B` |
| Adaption dataset (full) | `bc6b9df4-2526-4e34-8fc5-9a17cae650f7` (`nullsafe-train-v1`, 1,003 rows) |
| Adaption dataset (pilot) | `2d2b1878-9159-427b-8bb8-62e110916f9b` (`nullsafe-pilot`, 24 rows) |
| AutoScientist run | `31d150c1-f60e-48b9-a0ea-a4626c609c38` |
| Run config | LoRA r=16, 1 epoch, lr 5e-5, all-linear, max_iterations=1 |
| CUAD source | `data/raw/cuad/data/CUADv1.json` (510 contracts) |
| Local repo | `~/Documents/Projects/adaption-nullsafe` |
| HackCulture entry | ⬜ not submitted (window 10–17 Dec) |

## Next actions

1. [ ] Wait for run `31d150c1` → record status, `best_win_rate`, credit burn in the *Run log*.
2. [ ] Download the checkpoint: `python scripts/download_checkpoint.py --run-id 31d150c1-...`
3. [ ] Stand up a Qwen3.5-4B endpoint for the base-model baseline (A100 vLLM or Modal; see `docs/EVAL.md`).
4. [ ] Baseline: `make baseline EVAL=data/test.jsonl` and `EVAL=data/test_traps.jsonl`.
5. [ ] Score the tuned checkpoint on the same two files; write both rows into `results/REPORT.md`.
6. [ ] Merge LoRA → full weights, push to Hugging Face **and** Kaggle.
7. [ ] Fill `docs/MODEL-CARD.md` and `docs/SUBMISSION.md`.
8. [ ] Submit on HackCulture before **17 Dec 2026, 11:59 PM**.

## Blockers

- **Baseline endpoint.** No GPU on this workstation; Adaption's hosted inference does not serve
  the 4B base model. Need either a vLLM URL from the A100 or a Modal deployment.
- **Credit balance.** No balance endpoint in the API; check the Adaption dashboard manually.
- **Entrant identity.** HackCulture rules: individual submission. Confirm the submitting name
  and the email that should own the prize before the final submit.

## Run log

| Date | Item | Result |
|---|---|---|
| 2026-12-04 | CUAD clone + split | 510 contracts → 403/52/55 |
| 2026-12-04 | Train set | 1,003 rows (403 base + 401 teaser + 199 negation) |
| 2026-12-04 | Upload full dataset | `bc6b9df4…`, 1,003 rows, succeeded |
| 2026-12-04 | `recommend_hyperparams` | LoRA r16 / 1 epoch / lr 5e-5 |
| 2026-12-04 | Launch run `31d150c1` | running, 0/1 iterations |

## Decisions

| Date | Decision | Why |
|---|---|---|
| 2026-12-04 | Contract clauses (CUAD), not web listings | Distinct from the Halo entry; absence is natural; public gold labels |
| 2026-12-04 | `null` = absent from the document, evidence is a verbatim span | Simple to validate and hard to fake |
| 2026-12-04 | Include trap variants in training | Reaches 1,000 rows with purposeful data instead of duplicates |
| 2026-12-04 | 1 iteration first | Measure credit burn before a larger run |
