# Evaluating a model (base or tuned)

`scripts/baseline.py` talks to any **OpenAI-compatible** `/chat/completions`
endpoint. It sends the exact flat prompt used in training and writes predictions
plus a score report.

```bash
export BASELINE_BASE_URL=http://<host>:8000/v1
export BASELINE_MODEL=Qwen/Qwen3.5-4B
export BASELINE_API_KEY=none

python scripts/baseline.py --eval data/test.jsonl --out data/preds_base.jsonl
python scripts/baseline.py --eval data/test_traps.jsonl --out data/preds_base_traps.jsonl
```

## Getting the base model endpoint

Adaption's hosted inference does **not** serve Qwen3.5-4B (only large models),
and this workstation has no GPU. Two options:

### A. vLLM on your A100 / A6000

```bash
pip install vllm
# A100 80GB: start moderate; raise --max-model-len once KV cache allows
vllm serve Qwen/Qwen3.5-4B \
  --max-model-len 65536 \
  --dtype bfloat16 \
  --port 8000
```

Then run the scorer from this machine against `http://<gpu-host>:8000/v1`.
If the host is not on your LAN, expose it over a tunnel and use that URL.

### B. Modal (no local GPU needed)

`modal_app.py` deploys two endpoints: `serve_base` and `serve_tuned` (the latter mounts
the downloaded LoRA adapter from `models/<run-id>/`).

```bash
pip install -r requirements-optional.txt
modal token set --token-id ... --token-secret ...
modal deploy modal_app.py
```

Copy the URLs it prints. Base eval:

```bash
export BASELINE_BASE_URL=<serve_base-url>/v1
export BASELINE_MODEL=Qwen/Qwen3.5-4B
python scripts/baseline.py --eval data/test.jsonl --out data/preds_base.jsonl
```

Tuned eval: same command with `BASELINE_MODEL=nullsafe` and the `serve_tuned` URL.

- GPU defaults to `A100-80GB`; override with `MODAL_GPU=...`.
- Endpoints scale to zero 20 minutes after the last request.
- `HF_TOKEN` is passed through if present (Qwen is public today).

### Adapter base mismatch

`adapter_config.json` names `togethercomputer/Qwen3.5-4B` as its base. That repo is
private to Adaption. `Qwen/Qwen3.5-4B` is public, has the same architecture
(`Qwen3_5ForConditionalGeneration`), and is what we merge/serve against. If vLLM refuses
the adapter, merge on a GPU first with `scripts/merge_lora.py` and serve the merged model.

## Notes

- Test rows are long (up to ~85k tokens). `--max-model-len` must exceed the
  longest row or vLLM will reject it.
- Do **not** share SSH keys or GPU passwords with the agent. A reachable
  endpoint URL is enough, and only for the duration of the eval.
- Score base and tuned with the **same** `--eval` file; that is the only
  comparison the judges care about.
