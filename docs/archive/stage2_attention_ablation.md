# Stage 2 Attention Ablation

This stage closes one of the main gaps between the current project and the proposal:
the proposal explicitly mentions lightweight attention variants such as ECA and CA.

## Goal

Run the next official ablation with Coordinate Attention (CA) on top of the current
YOLOv8n baseline.

Recommended run order:

1. `yolov8n_base` (already completed)
2. `yolov8n_eca_neck` (already completed)
3. `yolov8n_ca_neck` (next run)

## New CLI options

The training, evaluation, inference, and export entry points now support:

- `--attention ca_neck`
- `--attention ca_backbone_neck`

The recommended first experiment is `ca_neck` because it is the fairest comparison
against the existing `eca_neck` result.

## AutoDL command

Run this single-stage script on AutoDL:

```bash
cd /root/autodl-tmp/graduation_yolo
bash scripts/autodl_run_stage2_attention.sh
```

Equivalent direct command:

```bash
python src/train.py \
  --model yolov8n.pt \
  --data /root/autodl-tmp/data/yolo_format/dataset.yaml \
  --epochs 300 \
  --imgsz 640 \
  --batch 16 \
  --optimizer SGD \
  --lr0 0.01 \
  --momentum 0.937 \
  --weight_decay 0.0005 \
  --device 0 \
  --attention ca_neck \
  --project outputs \
  --name yolov8n_ca_neck \
  --notes "official ca neck ablation"
```

## Test-set evaluation

After training finishes:

```bash
python src/eval.py \
  --weights runs/detect/outputs/yolov8n_ca_neck/weights/best.pt \
  --data /root/autodl-tmp/data/yolo_format/dataset.yaml \
  --imgsz 640 \
  --batch 64 \
  --device 0 \
  --split test
```

## Summary and comparisons

Refresh the experiment table:

```bash
python scripts/summarize_runs.py \
  --runs-root runs/detect/outputs \
  --output outputs/experiment_summary.csv
```

Compare CA against the base model:

```bash
python scripts/compare_runs.py \
  --summary outputs/experiment_summary.csv \
  --baseline yolov8n_base \
  --candidate yolov8n_ca_neck \
  --output outputs/compare_base_vs_ca.md
```

Compare CA against ECA:

```bash
python scripts/compare_runs.py \
  --summary outputs/experiment_summary.csv \
  --baseline yolov8n_eca_neck \
  --candidate yolov8n_ca_neck \
  --output outputs/compare_eca_vs_ca.md
```

## What to save back from AutoDL

At minimum, keep:

- `runs/detect/outputs/yolov8n_ca_neck/weights/best.pt`
- `runs/detect/outputs/yolov8n_ca_neck/results.csv`
- `runs/detect/outputs/yolov8n_ca_neck/experiment_meta.yaml`
- `runs/detect/val*/`
- `outputs/experiment_summary.csv`
- `outputs/compare_base_vs_ca.md`
- `outputs/compare_eca_vs_ca.md`
