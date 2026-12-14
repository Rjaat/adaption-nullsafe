# STATE — resume here

> **Protocol:** read this file, do the first unchecked item under *Next actions*, then update
> this file and commit. Keep it short and current. This is the only file you need to read
> after cloning on a new machine.

**Last updated:** 2026-12-14 (SUBMITTED)
**Current phase:** Phase 6 — under review
**Overall status:** ✅ Submitted 2026-12-14 14:09 IST. Submission ID `6b1fab572d3e8ef540743939`, status *Under Review*. Nothing is editable now.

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
| HF model | https://huggingface.co/RJaat/nullsafe-qwen3.5-4b (public, 9.1 GB merged) |
| HF dataset | https://huggingface.co/datasets/RJaat/nullsafe-contracts (public, 1,003 rows) |
| Kaggle model | https://www.kaggle.com/models/meraaz/nullsafe-qwen3-5-4b |
| Entrant | **Rajesh Kumar Jat** · `rajgadhwal99@gmail.com` |
| Eval endpoint | A100 vLLM (LAN, retired) + Modal endpoints below |
| Modal `serve_base` | `https://rajgadhwal99--nullsafe-vllm-serve-base.us-east.modal.run/v1` |
| Modal `serve_tuned` | `https://rajgadhwal99--nullsafe-vllm-serve-tuned.us-east.modal.run/v1` (model id `nullsafe`) |
| HackCulture entry | ✅ **submitted** 2026-12-14 · ID `6b1fab572d3e8ef540743939` |
| LinkedIn post | https://lnkd.in/p/g2AKaeqb |
| X post | https://x.com/rajeshjaat__/status/2132340192057098357 |

## Next actions

1. [x] Run `31d150c1` succeeded → win rate 0.6182, 34 steps, loss 0.112 → 0.038.
2. [x] Download the checkpoint → `models/31d150c1-…/` (LoRA adapter, 82.4 MB).
3. [x] Serve Qwen3.5-4B: A100 endpoint + Modal `serve_base` / `serve_tuned`.
4. [x] Baseline test split: 53/53 scored (`results/REPORT.md`).
5. [x] Tuned eval: 53/53 contracts + 100/100 traps. Base traps 68/100 (same 68 compared).
6. [x] Results written to `results/REPORT.md`.
7. [x] Merge LoRA → full weights, push to Hugging Face.
8. [x] Upload the merged weights to Kaggle as a Model.
9. [x] Add both links to `docs/MODEL-CARD.md`, `docs/SUBMISSION.md`, `STATE.md`.
10. [x] Fill `docs/MODEL-CARD.md` and `docs/SUBMISSION.md` with real numbers.
11. [x] GitHub repo is public (audited: no secrets, no `.env`, largest object 31 KB).
12. [ ] Optional: Collections is not on the account yet. If it appears, use `docs/COLLECTION.md`. Otherwise use Visualize Data's null-rate proxy and do not block submission.
13. [ ] Optional: submit the run to the AutoScientist leaderboard if the run page offers it.
14. [x] Submit on HackCulture — 2026-12-14, ID `6b1fab572d3e8ef540743939`.
15. [ ] Dec 19: check top-10 announcement. Dec 21: winners.

## Blockers

- **Visualize Collections.** Not visible on the account on Dec 8 (staged rollout). Use the
  Visualize Data null-rate proxy or the local charts; do not block submission.

- **Baseline endpoint.** Done. Base test 53/53; base traps 68/100 (optional to finish).
- **Tuned endpoint.** Done. Modal app stopped to stop billing.
- **Release credentials.** Need `HF_TOKEN` and Kaggle credentials in `.env` (not yet present)
  before merging/pushing. Do not commit them.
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
| 2026-12-04 | Tuned test | **53/53**: schema **1.000** · F1 **0.939** · abstain 0.895 · halluc **0.105** · support 0.984 |
| 2026-12-04 | Tuned traps | **100/100**: schema 0.980 · F1 0.930 · abstain 0.900 · halluc 0.100 · support 0.987 |
| 2026-12-04 | Modal app | stopped after eval (cost control) |
| 2026-12-07 | Merge + HF push | LoRA merged into `Qwen/Qwen3.5-4B`, 9.1 GB pushed to `RJaat/nullsafe-qwen3.5-4b` |
| 2026-12-07 | HF dataset | `RJaat/nullsafe-contracts`, 1,003 rows, CC BY 4.0 |
| 2026-12-07 | Kaggle model | `meraaz/nullsafe-qwen3-5-4b`, PyTorch version created |
| 2026-12-07 | Repo public | audited, fresh-clone tests pass (20/20) |
| 2026-12-08 | Charts + collection plan | `results/charts/`, `docs/COLLECTION.md` |
| 2026-12-08 | Collections unavailable | staged rollout; documented the proxy path instead |
| 2026-12-08 | Error analysis | per-field regressions found: expiration date, agreement date, non-compete |
| 2026-12-14 | **Submitted** | submission `6b1fab572d3e8ef540743939`, under review |

## Decisions

| Date | Decision | Why |
|---|---|---|
| 2026-12-04 | Contract clauses (CUAD), not web listings | Distinct from earlier web-extraction work; absence is natural; public gold labels |
| 2026-12-04 | `null` = absent from the document, evidence is a verbatim span | Simple to validate and hard to fake |
| 2026-12-04 | Include trap variants in training | Reaches 1,000 rows with purposeful data instead of duplicates |
| 2026-12-04 | 1 iteration first | Measure credit burn before a larger run |
