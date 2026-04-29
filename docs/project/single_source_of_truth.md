# Single Source Of Truth

这是本项目唯一认可的目录与命名规范。  
如果后续出现“路径不对”“不知道文件该放哪”“前端读不到结果”之类的问题，优先回到本文档核对，而不是继续在旧目录上打补丁。

## 1. 标准位置

本地代码：

```text
D:\Z\graduation_yolo
```

本地数据集：

```text
D:\Z\data\yolo_format_v5
```

AutoDL 代码：

```text
/root/autodl-tmp/graduation_yolo
```

AutoDL 数据集：

```text
/root/autodl-tmp/data/yolo_format_v5
```

当前正式训练统一使用真实 5 类版本：

- `ship`
- `boat`
- `buoy`
- `person`
- `dock`

旧的 `yolo_format` 只保留为历史审计对象，不再作为正式训练入口。

## 2. 结果该放哪里

- 正式训练模型：`models/core/`
- 对比基线：`models/baselines/`
- 非主线消融：`models/ablation/`
- 辅助实验与增强实验：`models/auxiliary/`
- 预训练权重：`models/pretrained/`
- 实验总表：`results/tables/`
- 对比报告：`results/comparisons/`
- 鲁棒性结果：`results/robustness/`
- 推理输出：`results/inference/`
- 关键日志：`results/logs/`

不再把 `runs/`、`outputs/` 作为主线目录使用。  
它们只允许存在于归档区，不再作为日常查看入口。

## 3. 论文主线模型命名

核心 6 个实验模型：

1. `yolov8n_base3`
2. `yolov8n_eca_neck3`
3. `yolov8n_ca_neck`
4. `yolov8n_cbam_neck`
5. `yolov8n_varifocal3`
6. `yolov8n_cbam_neck_bifpn`

对比基线：

1. `yolov5s_baseline2`
2. `yolov8s_baseline2`

## 4. AutoDL 训练入口

统一只走这一组命令：

```bash
cd /root/autodl-tmp/graduation_yolo
bash scripts/remote/autodl_doctor.sh
bash scripts/train/autodl_train.sh stage1
bash scripts/train/autodl_train.sh stage2_ca
bash scripts/train/autodl_train.sh stage2_cbam
bash scripts/train/autodl_train.sh stage3_varifocal
bash scripts/train/autodl_train.sh stage4_bifpn
bash scripts/train/autodl_train.sh stage_compare
```

## 5. 本地刷新结果入口

```bash
python scripts/eval/summarize_runs.py --runs-root models --output results/tables/experiment_summary.csv
python scripts/eval/refresh_local_evidence.py --project-root .
```

## 6. 恢复与排错原则

- 数据路径问题，先跑：`bash scripts/remote/autodl_doctor.sh`
- 数据目录丢失，再跑：`bash scripts/remote/autodl_restore_data.sh`
- 前端读不到模型，先检查 `models/` 和 `results/tables/experiment_summary.csv`
- 不要再把新文件放回 `runs/` 和 `outputs/`
