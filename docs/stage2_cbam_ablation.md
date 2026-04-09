# Stage 2 CBAM Ablation

This stage extends the attention ablation matrix so the project matches the
proposal more closely. The proposal explicitly mentions lightweight attention
variants such as ECA, CA, and CBAM.

## Goal

Run the next official ablation with CBAM on top of the existing YOLOv8n setup.

Recommended run order:

1. `yolov8n_base`
2. `yolov8n_eca_neck`
3. `yolov8n_ca_neck`
4. `yolov8n_cbam_neck`

## New CLI options

The training, evaluation, inference, and export entry points now support:

- `--attention cbam_neck`
- `--attention cbam_backbone_neck`

The recommended first experiment is `cbam_neck` because it stays comparable to
the finished `eca_neck` and planned `ca_neck` runs.

## AutoDL command

Run this single-stage script on AutoDL:

```bash
cd /root/autodl-tmp/graduation_yolo
bash scripts/autodl_run_stage2_cbam.sh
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
  --attention cbam_neck \
  --project outputs \
  --name yolov8n_cbam_neck \
  --notes "official cbam neck ablation"
```

## Test-set evaluation

After training finishes:

```bash
python src/eval.py \
  --weights runs/detect/outputs/yolov8n_cbam_neck/weights/best.pt \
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

Compare CBAM against the base model:

```bash
python scripts/compare_runs.py \
  --summary outputs/experiment_summary.csv \
  --baseline yolov8n_base \
  --candidate yolov8n_cbam_neck \
  --output outputs/compare_base_vs_cbam.md
```

Compare CBAM against ECA:

```bash
python scripts/compare_runs.py \
  --summary outputs/experiment_summary.csv \
  --baseline yolov8n_eca_neck \
  --candidate yolov8n_cbam_neck \
  --output outputs/compare_eca_vs_cbam.md
```

Compare CBAM against CA:

```bash
python scripts/compare_runs.py \
  --summary outputs/experiment_summary.csv \
  --baseline yolov8n_ca_neck \
  --candidate yolov8n_cbam_neck \
  --output outputs/compare_ca_vs_cbam.md
```
