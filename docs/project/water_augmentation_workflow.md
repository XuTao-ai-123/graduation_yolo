# 水面专属增强与数据扩容流程

本流程用于补齐开题报告中的“水面专属增强（雨雾/逆光/倒影/噪声）”和“数据规模不足”缺口。

## 1) 生成增强数据集

在本地或 AutoDL 执行：

```bash
python scripts\data\build_water_augmented_dataset.py \
  --data /root/autodl-tmp/data/yolo_format_v5/dataset.yaml \
  --output-root /root/autodl-tmp/data/yolo_water_aug \
  --target-total-images 8000 \
  --max-aug-per-source 4 \
  --link-original
```

输出：

1. `/root/autodl-tmp/data/yolo_water_aug/dataset.yaml`
2. `/root/autodl-tmp/data/yolo_water_aug/augmentation_manifest.csv`

## 2) 用增强数据训练（示例）

```bash
python src\train.py \
  --model yolov8n.pt \
  --data /root/autodl-tmp/data/yolo_water_aug/dataset.yaml \
  --epochs 300 \
  --imgsz 640 \
  --batch 16 \
  --optimizer SGD \
  --lr0 0.01 \
  --momentum 0.937 \
  --weight_decay 0.0005 \
  --device 0 \
  --project models/auxiliary \
  --name yolov8n_wateraug \
  --notes "water-scene augmented dataset"
```

## 3) 论文口径建议

1. 明确说明“扩容方式为有标注数据的水面场景增强（不改变框标注）”。
2. 报告原始规模和扩容后规模两组数字。
3. 单独给出“有增强 vs 无增强”消融表。
