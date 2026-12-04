#!/usr/bin/env bash
# Fetch CUAD v1 once. Skips if already extracted.
set -euo pipefail
cd "$(dirname "$0")/.."

DEST="data/raw/cuad"
TARGET="$DEST/data/CUADv1.json"

if [ -f "$TARGET" ]; then
  echo "CUAD already present: $TARGET"
  exit 0
fi

mkdir -p data/raw
rm -rf "$DEST"
echo "cloning CUAD (shallow)…"
git clone --depth 1 https://github.com/TheAtticusProject/cuad.git "$DEST"

echo "extracting data.zip…"
unzip -o -q "$DEST/data.zip" -d "$DEST/data"

test -f "$TARGET" || { echo "CUADv1.json missing after extract"; exit 1; }
echo "CUAD ready: $TARGET ($(du -h "$TARGET" | cut -f1))"
