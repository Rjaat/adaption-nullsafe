PY ?= python3
VENV ?= .venv
BIN := $(VENV)/bin
export PYTHONPATH := src

CUAD ?= data/raw/cuad/data/CUADv1.json
ITERS ?= 1
OUT ?= data/preds_base.jsonl

.PHONY: bootstrap status test cuad dataset adaption upload train checkpoint baseline clean

bootstrap:
	bash scripts/bootstrap.sh

status:
	@sed -n '1,80p' STATE.md

test:
	$(BIN)/python -m unittest discover -s tests -v

cuad:
	bash scripts/download_cuad.sh

# CUAD -> splits -> SFT export
dataset: cuad
	$(BIN)/python -m nullsafe.build_dataset --cuad "$(CUAD)" --out-dir data --make-traps
	$(BIN)/python scripts/prepare_adaption.py

# Rebuild only the Adaption export from existing splits
adaption:
	$(BIN)/python scripts/prepare_adaption.py

upload:
	@test -n "$(FILE)" || (echo "usage: make upload FILE=data/adaption/train.jsonl NAME=nullsafe-train-v1" && exit 1)
	@test -n "$(NAME)" || (echo "NAME is required" && exit 1)
	$(BIN)/python scripts/upload_dataset.py --file "$(FILE)" --name "$(NAME)"

train:
	@test -n "$(DATASET_ID)" || (echo "usage: make train DATASET_ID=... [ITERS=1]" && exit 1)
	$(BIN)/python scripts/train_adaption.py --dataset-id "$(DATASET_ID)" --max-iterations $(ITERS)

checkpoint:
	@test -n "$(RUN_ID)" || (echo "usage: make checkpoint RUN_ID=..." && exit 1)
	$(BIN)/python scripts/download_checkpoint.py --run-id "$(RUN_ID)" --extract

baseline:
	@test -n "$(EVAL)" || (echo "usage: make baseline EVAL=data/test.jsonl [OUT=...]" && exit 1)
	$(BIN)/python scripts/baseline.py --eval "$(EVAL)" --out "$(OUT)"

clean:
	rm -rf .pytest_cache
	find . -name '__pycache__' -type d -prune -exec rm -rf {} +
