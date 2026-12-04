# RUNBOOK — Adaption pipeline

Exact steps and gotchas for the Adaptive Intelligence Challenge.

## 1. Upload the SFT file

```bash
python scripts/upload_dataset.py --file data/adaption/train.jsonl --name nullsafe-train-v1
```

- `processing_mode="raw"` is correct: the file already has prompt/completion columns.
- **Do not** call `datasets.adapt` for this workflow.
- Raw uploads are renamed on the server to `original_prompt`, `original_completion`,
  `enhanced_prompt`, `enhanced_completion`. Pass those names in AutoScientist's
  `column_mapping`, or inference/training fails with *"Selected columns ... are not in
  this dataset"*.

## 2. Inspect hyperparameters (free)

```python
from adaption import Adaption
c = Adaption()
print(c.autoscientist.recommend_hyperparams(
    dataset_id="<dataset-id>",
    model="Qwen/Qwen3.5-4B",
).model_dump())
```

Resolved defaults we got: `lora_r=16`, `lora_alpha=32`, `n_epochs=1`, `lr=5e-5`,
`all-linear`, `train_on_inputs=false`.

## 3. Train

```bash
python scripts/train_adaption.py --dataset-id <id> --max-iterations 1
```

- `data_format="chat"` applies the model chat template; keep it.
- `column_mapping={"prompt": "original_prompt", "completion": "original_completion"}`.
- `max_iterations` 1–5. Start at 1 to measure burn.
- `augmentation_domain_rows=0` because the dataset already clears the 1,000-row minimum.
  Add `--general-rows N` only if general ability degrades.
- Use an `idempotency_key` so a retry does not start a second billable run.

## 4. Monitor

```python
run = c.autoscientist.get("<run-id>")
print(run.status, run.iterations_completed, run.best_win_rate)
```

Terminal states: `succeeded`, `failed`, `cancelled`. Check `run.error` on failure.

## 5. Download and export

The artifact is a `.tgz` containing the **best** iteration, not necessarily the last.

- If it contains a LoRA adapter, merge it into the base with PEFT, then push the merged
  model. "Open weights" should mean a loadable model, not only an adapter.
- Publish to **both** Hugging Face and Kaggle — the rules require both.
- Include the dataset, the model card, and a one-command eval.

## 6. Judging map

| Criterion | Where it is demonstrated |
|---|---|
| Measurable improvement | `results/REPORT.md`, same eval for base and tuned |
| Dataset quality/originality | `docs/DATA-DESIGN.md`, trap design, `data/stats.json` |
| Real-world applicability | Abstention as the product value; hallucination rate |
| Use of Adaptive Data / AutoScientist / Visualize | This runbook + screenshots in the writeup |
| Open release quality | Model card, HF + Kaggle, reproducible commands |

## Credits

No balance endpoint exists in the API. Track spend manually in `STATE.md` after each run.
