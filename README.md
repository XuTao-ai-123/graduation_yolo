# Graduation YOLO

水面目标检测毕业设计项目。仓库按“本地前端 + AutoDL 训练 + 结果回传”组织。

## 先看

- `PROJECT_TREE.md`：目录总览
- `docs/project/single_source_of_truth.md`：路径和命名规范
- `docs/project/autodl_quickstart.md`：AutoDL 训练入口
- `docs/project/autodl_result_return_workflow.md`：结果回传和本地汇总

## 研究主线

- 数据集：`D:\Z\data\yolo_format_v5`
- 类别：`ship`、`boat`、`buoy`、`person`、`dock`
- 训练平台：AutoDL
- 本地职责：前端展示、结果汇总、论文材料整理

## 主线模型

核心 6 个实验：

1. `yolov8n_base3`
2. `yolov8n_eca_neck3`
3. `yolov8n_ca_neck`
4. `yolov8n_cbam_neck`
5. `yolov8n_varifocal3`
6. `yolov8n_cbam_neck_bifpn`

对比基线：

1. `yolov5s_baseline2`
2. `yolov8s_baseline2`

## 目录约定

- `src/`：训练、推理、评估核心代码
- `frontend/`：本地系统界面
- `scripts/train/`：AutoDL 训练入口
- `scripts/eval/`：结果汇总与对比
- `scripts/remote/`：同步、恢复、拉回结果
- `models/core/`：论文主线模型
- `models/baselines/`：对比基线
- `models/ablation/`：消融模型
- `results/tables/`：实验总表和证据状态
- `results/comparisons/`：模型对比报告
- `results/robustness/`：鲁棒性结果
- `thesis/`：开题、草稿和终稿材料

## 当前可用结果

- 实验总表：`results/tables/experiment_summary.csv`
- 本地证据状态：`results/tables/local_evidence_status.md`
- 模型对比：`results/comparisons/`

## 常用命令

同步数据到 AutoDL：

```powershell
cd d:\Z\graduation_yolo
powershell -ExecutionPolicy Bypass -File scripts\remote\autodl_sync_dataset.ps1
```

AutoDL 训练：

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

本地刷新结果：

```powershell
cd d:\Z\graduation_yolo
python scripts\eval\summarize_runs.py --runs-root models --output results\tables\experiment_summary.csv
python scripts\eval\refresh_local_evidence.py --project-root .
```

AutoDL 绠€娲佽缁冭繘搴︾洃鐪嬶細
```bash
cd /root/autodl-tmp/graduation_yolo
bash scripts/remote/autodl_watch_progress.sh --run-name yolov8n_cbam_neck_bifpn --interval 60
```

鍙湅涓€娆″綋鍓嶈繘搴︼細
```bash
cd /root/autodl-tmp/graduation_yolo
bash scripts/remote/autodl_watch_progress.sh --run-name yolov8n_cbam_neck_bifpn --once
```
