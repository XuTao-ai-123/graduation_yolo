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

BASE_RUN="${BASE_RUN:-yolov8n_base3}"
CBAM_RUN="${CBAM_RUN:-yolov8n_cbam_neck}"
BIFPN_RUN="${BIFPN_RUN:-yolov8n_cbam_neck_bifpn}"

echo "[stage4] BASE_RUN=${BASE_RUN}"
echo "[stage4] CBAM_RUN=${CBAM_RUN}"
echo "[stage4] BIFPN_RUN=${BIFPN_RUN}"

bash "$PROJECT_ROOT/scripts/remote/autodl_train_guard.sh" \
  --run-name "$BIFPN_RUN" \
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
  --neck_fusion bifpn_detect \
  --cls_loss bce \
  --project models/core \
  --name "$BIFPN_RUN" \
  --notes "stage4 mainline cbam+bifpn ablation with bce"

"$PYTHON_BIN" scripts/eval/refresh_local_evidence.py \
  --project-root .

grep -E "^(${BASE_RUN}|${CBAM_RUN}|${BIFPN_RUN})," results/tables/experiment_summary.csv || true
