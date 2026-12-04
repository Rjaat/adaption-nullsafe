PY ?= python3
export PYTHONPATH := src

.PHONY: test dataset baseline adaption clean

test:
	$(PY) -m unittest discover -s tests -v

# CUAD=/path/to/CUAD_v1.json make dataset
dataset:
	@test -n "$(CUAD)" || (echo "usage: CUAD=/path/to/CUAD_v1.json make dataset" && exit 1)
	$(PY) -m nullsafe.build_dataset --cuad "$(CUAD)" --out-dir data --make-traps

# EVAL=data/test.jsonl make baseline
baseline:
	@test -n "$(EVAL)" || (echo "usage: EVAL=data/test.jsonl make baseline" && exit 1)
	$(PY) scripts/baseline.py --eval "$(EVAL)" --out data/preds_base.jsonl

adaption:
	$(PY) scripts/prepare_adaption.py

clean:
	rm -rf __pycache__ src/**/__pycache__ tests/**/__pycache__ .pytest_cache
