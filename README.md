# YOLO 水面目标检测（毕业设计工程脚手架）

本工程用于配合你的开题报告落地：先在本地/AutoDL 跑通 **YOLOv8 基线训练、验证、导出**，再逐步实现注意力、多尺度融合、损失函数与水面专属数据增强的改进与消融实验。

## 1. 数据集

你当前的数据已在：
`d:\Z\data\yolo_format\dataset.yaml`

该 `dataset.yaml` 采用相对路径：
`train/images` / `val/images` / `test/images`

因此在 AutoDL 上只要保持“yaml 与 train/val/test 目录同级”即可正常使用。

## 2. 本地快速开始

### 安装依赖

```bash
pip install -r requirements.txt
```

### 数据审计（建议先执行）

```bash
python scripts/analyze_dataset.py ^
  --data "..\data\yolo_format\dataset.yaml"
```

### 训练（基线 YOLOv8n）

```bash
python src/train.py ^
  --model yolov8n.pt ^
  --data "..\data\yolo_format\dataset.yaml" ^
  --epochs 300 ^
  --imgsz 640 ^
  --batch 16 ^
  --optimizer SGD ^
  --lr0 0.01 ^
  --momentum 0.937 ^
  --weight_decay 0.0005 ^
  --device 0 ^
  --project outputs ^
  --name yolov8n_base
```

说明：
- `--data` 建议传入 `d:\Z\data\yolo_format\dataset.yaml` 的绝对路径，避免相对路径不一致。
- Windows + CUDA 环境下，`--device 0` 表示使用第一块 GPU；若无 GPU 可改成 `--device cpu`。
- 入口脚本已内置 Windows 本地 `torch/OpenMP` 冲突的兼容处理，便于直接运行。
- 训练与评估启动前会自动检查并修复 `labels.cache`，可避开部分 Windows 环境下的缓存重建问题。
- 每次训练结束后会在运行目录写入 `experiment_meta.yaml`，方便后续汇总实验表格。
- `--neck_fusion bifpn_detect` 提供了一个 BiFPN 风格的检测头前融合适配器，适合作为下一阶段的多尺度融合实验脚手架。

### 第一个消融：ECA 注意力

推荐先做颈部融合层的轻量注意力消融：

```bash
python src/train.py ^
  --model yolov8n.pt ^
  --data "..\data\yolo_format\dataset.yaml" ^
  --epochs 300 ^
  --imgsz 640 ^
  --batch 16 ^
  --optimizer SGD ^
  --lr0 0.01 ^
  --momentum 0.937 ^
  --weight_decay 0.0005 ^
  --device 0 ^
  --attention eca_neck ^
  --project outputs ^
  --name yolov8n_eca_neck
```

说明：
- `eca_neck` 默认作用在 `12,15,18,21` 这几个 YOLOv8n 的 neck 侧 `C2f` 层。
- 如果你想做更激进的版本，可以用 `--attention eca_backbone_neck`。
- 如果你要手动指定层，也可以用 `--attention-layers 12,15,18,21` 覆盖默认设置。

### 多尺度融合脚手架：BiFPN-style Detect Adapter

这是一个放在 `Detect` 前的 BiFPN 风格三尺度融合适配器。它不是“完全替换 PANet”的最终版，但非常适合先做实验验证：

```bash
python src/train.py ^
  --model yolov8n.pt ^
  --data "..\data\yolo_format\dataset.yaml" ^
  --epochs 300 ^
  --imgsz 640 ^
  --batch 16 ^
  --optimizer SGD ^
  --lr0 0.01 ^
  --momentum 0.937 ^
  --weight_decay 0.0005 ^
  --device 0 ^
  --neck_fusion bifpn_detect ^
  --project outputs ^
  --name yolov8n_bifpn_detect
```

如果要做组合实验：

```bash
python src/train.py ^
  --model yolov8n.pt ^
  --data "..\data\yolo_format\dataset.yaml" ^
  --epochs 300 ^
  --imgsz 640 ^
  --batch 16 ^
  --optimizer SGD ^
  --lr0 0.01 ^
  --momentum 0.937 ^
  --weight_decay 0.0005 ^
  --device 0 ^
  --attention eca_neck ^
  --neck_fusion bifpn_detect ^
  --project outputs ^
  --name yolov8n_eca_neck_bifpn
```

### 小规模联调（本地 CPU 推荐）

如果只是想先确认训练流程能跑通，不必直接跑满 300 epoch。可以先用未预训练结构和小比例数据做 smoke test：

```bash
python src/train.py ^
  --model yolov8n.yaml ^
  --data "..\data\yolo_format\dataset.yaml" ^
  --epochs 1 ^
  --fraction 0.02 ^
  --imgsz 640 ^
  --batch 4 ^
  --workers 0 ^
  --device cpu ^
  --project outputs ^
  --name smoke_test ^
  --exist_ok
```

### 验证

```bash
python src/eval.py ^
  --weights "outputs/yolov8n_base/weights/best.pt" ^
  --data "..\data\yolo_format\dataset.yaml" ^
  --imgsz 640 ^
  --device 0
```

### 导出（ONNX）

```bash
python src/export.py ^
  --weights "outputs/yolov8n_base/weights/best.pt" ^
  --imgsz 640 ^
  --device 0 ^
  --format onnx
```

### 实验结果汇总

```bash
python scripts/summarize_runs.py ^
  --runs-root runs\detect\outputs ^
  --output outputs\experiment_summary.csv
```

实验记录模板见：
`docs/experiment_log_template.md`

### 两个实验直接对比

```bash
python scripts/compare_runs.py ^
  --summary outputs\experiment_summary.csv ^
  --baseline yolov8n_base ^
  --candidate yolov8n_eca_neck ^
  --output outputs\compare_base_vs_eca.md
```

## 3. AutoDL 训练对接（建议）

AutoDL 环境一般是 Linux。你需要确保在任务环境里有两部分：
1) 代码：`graduation_yolo/`
2) 数据：`data/yolo_format/dataset.yaml` 以及同级的 `train/ val/ test/`

训练命令示例（在 AutoDL 的工作目录下）：

```bash
pip install -r graduation_yolo/requirements.txt

python graduation_yolo/src/train.py \
  --model yolov8n.pt \
  --data "data/yolo_format/dataset.yaml" \
  --epochs 300 \
  --imgsz 640 \
  --batch 16 \
  --optimizer SGD \
  --lr0 0.01 \
  --momentum 0.937 \
  --weight_decay 0.0005 \
  --device 0 \
  --project graduation_yolo/outputs \
  --name yolov8n_base_autodl
```

建议把 AutoDL 操作固定成这三步：

```bash
cd /root/autodl-tmp/graduation_yolo
git pull
bash scripts/autodl_doctor.sh
```

如果标准数据目录丢失，但文件存储里仍有完整数据，可执行：

```bash
cd /root/autodl-tmp/graduation_yolo
bash scripts/autodl_restore_data.sh
```

统一训练入口：

```bash
cd /root/autodl-tmp/graduation_yolo
bash scripts/autodl_train.sh stage1
bash scripts/autodl_train.sh stage2_ca
bash scripts/autodl_train.sh stage2_cbam
bash scripts/autodl_train.sh stage3_varifocal
```

完整约定见：
`docs/single_source_of_truth.md`

## 4. 下一步怎么做（对齐你的开题报告）

按你的“研究步骤”建议顺序：
1. 基线训练与评估（本脚手架已覆盖）
2. 注意力模块消融（CA/ECA/CBAM 等）
3. 多尺度融合（用 BiFPN 替代 PANet，或在 neck 处做等价改造）
4. Varifocal Loss 等损失替换（可能需要基于 ultralytics 源码做定制）
5. 水面专属数据增强与半监督（可先做增强，再做半监督）
6. 鲁棒性分组测试（强光/弱光/逆光、雾雨天气、目标尺度分桶）
7. TensorRT / ONNX 导出部署验证
