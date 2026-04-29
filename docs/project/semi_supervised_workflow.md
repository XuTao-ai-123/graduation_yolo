# 半监督伪标签流程（Teacher -> Student）

本流程用于补齐开题报告中的“少标注 + 无标注”半监督部分。

## 1) 从 SMD 视频提取无标注帧

```bash
python scripts/data/extract_unlabeled_frames.py \
  --videos-root /root/autodl-tmp/data/SMD \
  --output-images /root/autodl-tmp/data/unlabeled_smd/images \
  --frame-step 30 \
  --max-frames-per-video 300 \
  --manifest /root/autodl-tmp/data/unlabeled_smd/frame_manifest.csv
```

## 2) 用 teacher 生成伪标签

```bash
python scripts/data/generate_pseudo_labels.py \
  --weights models/core/yolov8n_base3/weights/best.pt \
  --source /root/autodl-tmp/data/unlabeled_smd/images \
  --output-root /root/autodl-tmp/data/pseudo_smd \
  --imgsz 640 \
  --conf 0.35 \
  --iou 0.60 \
  --device 0
```

输出目录包含：

1. `pseudo_smd/images`
2. `pseudo_smd/labels`
3. `pseudo_smd/pseudo_label_summary.csv`

## 3) 构建半监督训练集 yaml

```bash
python scripts/data/build_semi_supervised_dataset.py \
  --base-data /root/autodl-tmp/data/yolo_format/dataset.yaml \
  --pseudo-root /root/autodl-tmp/data/pseudo_smd \
  --output-root /root/autodl-tmp/data/yolo_semi_mix \
  --pseudo-ratio 1.0
```

输出：

1. `/root/autodl-tmp/data/yolo_semi_mix/dataset.yaml`
2. `/root/autodl-tmp/data/yolo_semi_mix/train_mixed.txt`

## 4) 训练 student（示例）

```bash
python src/train.py \
  --model yolov8n.pt \
  --data /root/autodl-tmp/data/yolo_semi_mix/dataset.yaml \
  --epochs 300 \
  --imgsz 640 \
  --batch 16 \
  --optimizer SGD \
  --lr0 0.01 \
  --momentum 0.937 \
  --weight_decay 0.0005 \
  --device 0 \
  --project models/auxiliary \
  --name yolov8n_semi_student \
  --notes "semi-supervised student from pseudo labels"
```

## 5) 论文口径建议

1. 明确 teacher 权重来源（例如 `yolov8n_base3`）。
2. 说明伪标签阈值（`conf/iou`）与伪标签数量。
3. 给出“纯监督 vs 半监督”对比结果。
