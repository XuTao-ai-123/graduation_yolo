#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "$SCRIPT_DIR/autodl_common.sh"

PROJECT_ROOT="$(resolve_project_root)"
DATA_YAML="$(resolve_data_yaml)"

print_runtime_layout "$PROJECT_ROOT" "$DATA_YAML"
cd "$PROJECT_ROOT"

python src/train.py \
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
  --project outputs \
  --name yolov8n_base

python src/train.py \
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
  --attention eca_neck \
  --project outputs \
  --name yolov8n_eca_neck \
  --notes "official eca neck ablation"

python src/train.py \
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
  --neck_fusion bifpn_detect \
  --project outputs \
  --name yolov8n_bifpn_detect \
  --notes "official bifpn-style detect ablation"

python src/train.py \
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
  --attention eca_neck \
  --neck_fusion bifpn_detect \
  --project outputs \
  --name yolov8n_eca_neck_bifpn \
  --notes "official eca plus bifpn combination"
