# 对比实验入口（YOLOv5s / YOLOv8s）

开题报告要求包含主流模型对比。项目已新增 AutoDL 对比阶段脚本。

## 运行方式

```bash
cd /root/autodl-tmp/graduation_yolo
bash scripts/autodl_train.sh stage_compare
```

该阶段会依次训练：

1. `yolov5s_baseline`
2. `yolov8s_baseline`

训练超参保持与主实验一致（300 epoch, 640, batch 16, SGD）。

## 汇总与对比

```bash
python scripts/summarize_runs.py --runs-root runs/detect/outputs --output outputs/experiment_summary.csv
python scripts/compare_runs.py --summary outputs/experiment_summary.csv --baseline yolov8n_base --candidate yolov5s_baseline --output outputs/compare_yolov8n_vs_yolov5s.md
python scripts/compare_runs.py --summary outputs/experiment_summary.csv --baseline yolov8n_base --candidate yolov8s_baseline --output outputs/compare_yolov8n_vs_yolov8s.md
```
