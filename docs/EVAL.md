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

Deploy a vLLM server on Modal, then use the public URL it prints. This uses the
existing Modal credits rather than the GPU boxes. The app lives outside this
repo because it needs Modal credentials.

## Notes

- Test rows are long (up to ~85k tokens). `--max-model-len` must exceed the
  longest row or vLLM will reject it.
- Do **not** share SSH keys or GPU passwords with the agent. A reachable
  endpoint URL is enough, and only for the duration of the eval.
- Score base and tuned with the **same** `--eval` file; that is the only
  comparison the judges care about.
