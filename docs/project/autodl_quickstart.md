# AutoDL Quickstart

## 1. AutoDL 上必须存在的两个目录

```text
/root/autodl-tmp/graduation_yolo
/root/autodl-tmp/data/yolo_format_v5
```

其中数据集必须满足：

```text
/root/autodl-tmp/data/yolo_format_v5/dataset.yaml
/root/autodl-tmp/data/yolo_format_v5/train
/root/autodl-tmp/data/yolo_format_v5/val
/root/autodl-tmp/data/yolo_format_v5/test
```

如果远端还没有这套数据，先在本地执行：

```powershell
cd d:\Z\graduation_yolo
powershell -ExecutionPolicy Bypass -File scripts\remote\autodl_sync_dataset.ps1
```

## 2. 第一次进入实例先做环境检查

```bash
cd /root/autodl-tmp
nvidia-smi
python -V
pip install -r graduation_yolo/requirements.txt
```

## 3. 先跑项目自检

```bash
cd /root/autodl-tmp/graduation_yolo
bash scripts/remote/autodl_doctor.sh
python scripts/data/analyze_dataset.py --data /root/autodl-tmp/data/yolo_format_v5/dataset.yaml
```

只要这两步通过，就说明代码路径和数据路径基本正确。

当前正式数据集应当显示：

- classes=`5 -> ship, boat, buoy, person, dock`
- `dock` 为真实大量样本，不再是旧错误映射

## 4. 正式训练顺序

先跑论文主线：

```bash
cd /root/autodl-tmp/graduation_yolo
bash scripts/train/autodl_train.sh stage1
bash scripts/train/autodl_train.sh stage2_ca
bash scripts/train/autodl_train.sh stage2_cbam
bash scripts/train/autodl_train.sh stage3_varifocal
bash scripts/train/autodl_train.sh stage4_bifpn
bash scripts/train/autodl_train.sh stage_compare
```

对应的主要输出目录：

- `models/core/`
- `models/baselines/`
- `models/ablation/`
- `results/tables/`
- `results/comparisons/`

## 5. 至少保留哪些文件

每个正式 run 至少要保留：

- `weights/best.pt`
- `results.csv`
- `args.yaml`
- `experiment_meta.yaml`
- `results.png`

## 6. 什么时候回本地

当 AutoDL 至少跑完核心模型后，就可以回本地执行：

```powershell
powershell -ExecutionPolicy Bypass -File scripts\remote\autodl_fetch_results.ps1 -Refresh
```

然后查看：

- `results/tables/experiment_summary.csv`
- `results/comparisons/`
- `results/robustness/`
