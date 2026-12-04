#!/usr/bin/env bash
# Idempotent environment setup. Safe to run on every new machine.
set -euo pipefail
cd "$(dirname "$0")/.."

PY="${PYTHON:-python3}"

"$PY" - <<'PY'
import sys
if sys.version_info < (3, 11):
    raise SystemExit(f"Python 3.11+ required, found {sys.version.split()[0]}")
print(f"python {sys.version.split()[0]} ok")
PY

if [ ! -d .venv ]; then
  echo "creating .venv"
  "$PY" -m venv .venv
fi
# shellcheck disable=SC1091
. .venv/bin/activate

python -m pip -q install --upgrade pip
python -m pip -q install -r requirements.txt
echo "dependencies installed"

if [ ! -f .env ]; then
  cp .env.example .env
  echo "created .env from .env.example — add ADAPTION_API_KEY"
fi

if ! grep -qE '^ADAPTION_API_KEY=.+' .env; then
  echo "WARNING: ADAPTION_API_KEY is empty in .env; Adaption steps will fail"
fi

python -m unittest discover -s tests -q
echo
echo "bootstrap ok. next:"
echo "  make dataset     # clone CUAD and build splits"
echo "  make status      # read STATE.md"
