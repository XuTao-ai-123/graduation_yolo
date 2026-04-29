# 鲁棒性分组测试流程

## 1. 生成自动分组

这一步会基于测试集自动生成：

- `brightness_low / brightness_mid / brightness_high`
- `size_small / size_medium / size_large`

同时还会产出：

- `results/robustness/robustness_groups.csv`
- `results/robustness/robustness_groups.md`
- `results/robustness/yamls/*.yaml`
- `results/robustness/manual_scene_labels_template.csv`

命令：

```bash
python scripts\data\generate_robustness_manifest.py ^
  --data "..\data\yolo_format_v5\dataset.yaml" ^
  --output-dir results\robustness
```

说明：

- 亮度分组是按整张图的平均灰度自动分箱，适合近似表示弱光/常规/强光。
- `逆光`、`雨雾` 这类场景无法仅靠文件名或平均亮度可靠判断，建议走人工标注 CSV。
- 尺度分组按目标框面积划分，和 `analyze_dataset.py` 的 small/medium/large 口径一致。
- 尺度分组会重叠，因为一张图里可能同时包含小目标和大目标。

## 2. 人工补充场景标签

脚本会自动生成模板：

`results/robustness/manual_scene_labels_template.csv`

填写方式：

- `image`: 保持原值，不要改路径
- `scene_group`: 例如 `backlit`、`foggy`、`rainy`
- `notes`: 可选备注

填写完成后重新生成一次分组：

```bash
python scripts\data\generate_robustness_manifest.py ^
  --data "..\data\yolo_format_v5\dataset.yaml" ^
  --output-dir results\robustness ^
  --scene-labels results\robustness\manual_scene_labels_template.csv
```

## 3. 批量跑分组评估

下面命令会读取 `robustness_groups.csv`，对每个分组自动调用一次验证，并汇总成一个 CSV 和一个 Markdown 表。

```bash
python scripts\eval\evaluate_robustness.py ^
  --weights "models\core\yolov8n_base3\weights\best.pt" ^
  --manifest results\robustness\robustness_groups.csv ^
  --device 0 ^
  --model_label yolov8n_base3
```

输出文件默认是：

- `results/robustness/yolov8n_base3_robustness.csv`
- `results/robustness/yolov8n_base3_robustness.md`

如果只想跑某几个分组：

```bash
python scripts/eval/evaluate_robustness.py ^
  --weights "models\core\yolov8n_base3\weights\best.pt" ^
  --manifest results\robustness\robustness_groups.csv ^
  --groups brightness_low,size_small ^
  --device 0 ^
  --model_label yolov8n_base3
```

## 4. 论文里怎么写

建议优先展示这几类：

- `brightness_low`: 弱光近似
- `brightness_high`: 强光近似
- `backlit`: 逆光
- `foggy` 或 `rainy`: 雨雾天气
- `size_small`: 小目标

如果论文里只放一张主表，可以从自动分组里挑 `brightness_low`、`brightness_high`、`size_small`，再配合人工标注的 `backlit`、`foggy/rainy`。  
