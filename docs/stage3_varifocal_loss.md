# Stage 3 Varifocal Loss

This stage closes another important proposal gap: classification-loss optimization.
The proposal explicitly mentions replacing the default classification loss with
Varifocal Loss while keeping YOLOv8's IoU/DFL regression design.

## Goal

Run an official ablation that changes only the classification loss:

1. `yolov8n_base`
2. `yolov8n_eca_neck`
3. `yolov8n_ca_neck`
4. `yolov8n_cbam_neck`
5. `yolov8n_varifocal`

## New CLI options

The training entry point now supports:

- `--cls_loss bce`
- `--cls_loss varifocal`
- `--vfl_gamma 2.0`
- `--vfl_alpha 0.75`

The recommended first loss-only experiment is `yolov8n_varifocal`, with no
attention or neck changes enabled.

## AutoDL command

Run this single-stage script on AutoDL:

```bash
cd /root/autodl-tmp/graduation_yolo
bash scripts/autodl_run_stage3_varifocal.sh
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
  --cls_loss varifocal \
  --project outputs \
  --name yolov8n_varifocal \
  --notes "official varifocal classification loss ablation"
```

## Test-set evaluation

After training finishes:

```bash
python src/eval.py \
  --weights runs/detect/outputs/yolov8n_varifocal/weights/best.pt \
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

Compare Varifocal against the base model:

```bash
python scripts/compare_runs.py \
  --summary outputs/experiment_summary.csv \
  --baseline yolov8n_base \
  --candidate yolov8n_varifocal \
  --output outputs/compare_base_vs_varifocal.md
```

Compare Varifocal against the strongest attention run:

```bash
python scripts/compare_runs.py \
  --summary outputs/experiment_summary.csv \
  --baseline yolov8n_eca_neck \
  --candidate yolov8n_varifocal \
  --output outputs/compare_eca_vs_varifocal.md
```
