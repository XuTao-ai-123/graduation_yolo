#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT_LOCAL="$(cd "$SCRIPT_DIR/../.." && pwd)"
# shellcheck source=/dev/null
source "$PROJECT_ROOT_LOCAL/scripts/remote/autodl_common.sh"

PROJECT_ROOT="$(resolve_project_root)"
DATA_YAML="$(resolve_data_yaml)"
PYTHON_BIN="$(resolve_python_bin)"

print_runtime_layout "$PROJECT_ROOT" "$DATA_YAML"
cd "$PROJECT_ROOT"

bash "$PROJECT_ROOT/scripts/remote/autodl_train_guard.sh" \
  --run-name yolov8n_cbam_neck \
  --project models/core \
  -- "$PYTHON_BIN" src/train.py \
  --model yolov8n.pt \
  --data "$DATA_YAML" \
  --epochs 300 \
  --imgsz 640 \
  --batch 16 \
  --optimizer SGD \
  --lr0 0.01 \
  --momentum 0.937 \
  --weight_decay 0.0005 \
  --device 0 \
  --exist_ok \
  --attention cbam_neck \
  --project models/core \
  --name yolov8n_cbam_neck \
  --notes "official cbam neck ablation"

"$PYTHON_BIN" scripts/eval/refresh_local_evidence.py \
  --project-root .
