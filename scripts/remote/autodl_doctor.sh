#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "$SCRIPT_DIR/autodl_common.sh"

PROJECT_ROOT="$(resolve_project_root)"
DATA_YAML="$(resolve_data_yaml)"
DATA_ROOT="$(dirname "$DATA_YAML")"
PYTHON_BIN="$(resolve_python_bin)"

print_runtime_layout "$PROJECT_ROOT" "$DATA_YAML"

echo "[autodl] python=$("$PYTHON_BIN" -V 2>&1)"
if command -v nvidia-smi >/dev/null 2>&1; then
  nvidia-smi --query-gpu=name,memory.total,memory.used --format=csv,noheader
else
  echo "[autodl] nvidia-smi not found"
fi

"$PYTHON_BIN" - <<PY
from pathlib import Path
import sys
root = Path(r"$DATA_ROOT")
for split in ("train", "val", "test"):
    image_dir = root / split / "images"
    label_dir = root / split / "labels"
    image_count = len(list(image_dir.glob("*"))) if image_dir.exists() else -1
    label_count = len(list(label_dir.glob("*.txt"))) if label_dir.exists() else -1
    print(f"[autodl] {split}: images={image_count} labels={label_count}")
PY

cd "$PROJECT_ROOT"
"$PYTHON_BIN" scripts/data/analyze_dataset.py --data "$DATA_YAML" --sample-images 10
