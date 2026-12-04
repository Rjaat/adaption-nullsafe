# STATE — resume here

> **Protocol:** read this file, do the first unchecked item under *Next actions*, then update
> this file and commit. Keep it short and current. This is the only file you need to read
> after cloning on a new machine.

**Last updated:** 2026-12-04 (session 2 — first run succeeded, checkpoint downloaded)
**Current phase:** Phase 3 — baseline + tuned evaluation
**Overall status:** 🟢 Run `31d150c1` succeeded (win rate 0.6182). Adapter downloaded. Blocked on a GPU endpoint for eval.

## Key IDs

| Item | Value |
|---|---|
| Adaption model | `Qwen/Qwen3.5-4B` |
| Adaption dataset (full) | `bc6b9df4-2526-4e34-8fc5-9a17cae650f7` (`nullsafe-train-v1`, 1,003 rows) |
| Adaption dataset (pilot) | `2d2b1878-9159-427b-8bb8-62e110916f9b` (`nullsafe-pilot`, 24 rows) |
| AutoScientist run | `31d150c1-f60e-48b9-a0ea-a4626c609c38` |
| Run result | `succeeded`, `best_win_rate=0.6182`, 34 steps, loss 0.112 → 0.038 |
| Checkpoint | `models/31d150c1-f60e-48b9-a0ea-a4626c609c38/` (82.4 MB LoRA adapter) |
| Adapter base (config) | `togethercomputer/Qwen3.5-4B` — merge against `Qwen/Qwen3.5-4B`, verify first |
| Run config | LoRA r=16, 1 epoch, lr 5e-5, all-linear, max_iterations=1 |
| CUAD source | `data/raw/cuad/data/CUADv1.json` (510 contracts) |
| Local repo | `~/Documents/Projects/adaption-nullsafe` |
| GitHub repo | https://github.com/Rjaat/adaption-nullsafe (private) |
| Entrant | **Rajesh Kumar Jat** · `rajgadhwal99@gmail.com` |
| Eval endpoint | `http://10.10.5.114:8000/v1` (base `Qwen/Qwen3.5-4B`, `max_model_len=65536`) |
| Modal `serve_base` | `https://rajgadhwal99--nullsafe-vllm-serve-base.us-east.modal.run/v1` |
| Modal `serve_tuned` | `https://rajgadhwal99--nullsafe-vllm-serve-tuned.us-east.modal.run/v1` (model id `nullsafe`) |
| HackCulture entry | ⬜ not submitted (window 10–17 Dec) |

## Next actions

1. [x] Run `31d150c1` succeeded → win rate 0.6182, 34 steps, loss 0.112 → 0.038.
2. [x] Download the checkpoint → `models/31d150c1-…/` (LoRA adapter, 82.4 MB).
3. [x] Serve Qwen3.5-4B: A100 endpoint + Modal `serve_base` / `serve_tuned`.
4. [x] Baseline test split: 53/53 scored (`results/REPORT.md`).
5. [ ] Finish base traps (68/100) and score the tuned checkpoint on both files.
6. [ ] Write both rows into `results/REPORT.md`.
7. [ ] Merge LoRA → full weights, push to Hugging Face **and** Kaggle.
8. [ ] Fill `docs/MODEL-CARD.md` and `docs/SUBMISSION.md`.
9. [ ] Submit on HackCulture before **17 Dec 2026, 11:59 PM**.

## Blockers

- **Baseline endpoint.** A100 `10.10.5.114:8000` went down after 25/53 rows. Modal
  `serve_base` is the fallback; reruns resume from `data/preds_base.jsonl`.
- **Tuned endpoint.** Not served yet. `models/nullsafe-adapter` is ready for vLLM
  `--enable-lora` or Modal `serve_tuned`.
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
| 2026-12-04 | Run `31d150c1` finished | **succeeded**, win 0.6182, 34 steps, loss 0.112 → 0.038 |
| 2026-12-04 | Download checkpoint | 82.4 MB LoRA adapter, extracted to `models/31d150c1-…/` |
| 2026-12-04 | Base eval on A100 | partial: 25/53 contracts, endpoint dropped (connection refused) |
| 2026-12-04 | Eval resume support | added; reruns continue from saved ids instead of restarting |
| 2026-12-04 | vLLM adapter copy | `models/nullsafe-adapter` (base name rewritten to `Qwen/Qwen3.5-4B`) |
| 2026-12-04 | Modal deploy | `serve_base` + `serve_tuned` deployed (A100-80GB, scale-to-zero 20 min) |
| 2026-12-04 | Base test | **53/53**: schema 0.377 · F1 0.552 · abstain 0.830 · halluc 0.170 · support 0.757 |
| 2026-12-04 | Base traps | stopped at 68/100 to fix Modal container fan-out |
| 2026-12-04 | Modal redeploy | `max_containers=1`, 5-min scale-down |

## Decisions

| Date | Decision | Why |
|---|---|---|
| 2026-12-04 | Contract clauses (CUAD), not web listings | Distinct from the Halo entry; absence is natural; public gold labels |
| 2026-12-04 | `null` = absent from the document, evidence is a verbatim span | Simple to validate and hard to fake |
| 2026-12-04 | Include trap variants in training | Reaches 1,000 rows with purposeful data instead of duplicates |
| 2026-12-04 | 1 iteration first | Measure credit burn before a larger run |
