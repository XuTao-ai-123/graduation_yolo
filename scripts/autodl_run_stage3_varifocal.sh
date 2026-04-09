#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="${PROJECT_ROOT:-/root/autodl-tmp/graduation_yolo}"
DATA_YAML="${DATA_YAML:-/root/autodl-tmp/data/yolo_format/dataset.yaml}"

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
  --cls_loss varifocal \
  --project outputs \
  --name yolov8n_varifocal \
  --notes "official varifocal classification loss ablation"
