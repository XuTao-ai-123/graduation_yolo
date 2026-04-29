# AutoDL 正式实验结果回传与本地汇总流程

## 1. 目标

本流程用于解决一个核心问题：

AutoDL 上跑完正式训练后，把 `best.pt`、`results.csv`、`args.yaml`、`experiment_meta.yaml`、实验图和对比文档稳定拉回本地，并刷新成本地论文和前端都能使用的一套证据口径。

## 2. 本地一键拉回

在 PowerShell 中执行：

```powershell
cd d:\Z\graduation_yolo
powershell -ExecutionPolicy Bypass -File scripts\remote\autodl_fetch_results.ps1 -Refresh
```

默认会尝试从 AutoDL 拉回这些 run：

1. `yolov8n_base3`
2. `yolov8n_eca_neck3`
3. `yolov8n_ca_neck`
4. `yolov8n_cbam_neck`
5. `yolov8n_varifocal3`
6. `yolov8n_cbam_neck_bifpn`
7. `yolov5s_baseline2`
8. `yolov8s_baseline2`

默认远端路径：

```text
/root/autodl-tmp/graduation_yolo
```

默认本地落点：

```text
D:\Z\graduation_yolo\models\incoming\<run_name>
```

## 3. 如果 AutoDL 端口不同

把 `-Server` 和 `-Port` 改成当前 AutoDL 实例给出的 SSH 信息：

```powershell
powershell -ExecutionPolicy Bypass -File scripts\remote\autodl_fetch_results.ps1 `
  -Server connect.westc.seetacloud.com `
  -Port 17862 `
  -Refresh
```

## 4. 只拉指定 run

```powershell
powershell -ExecutionPolicy Bypass -File scripts\remote\autodl_fetch_results.ps1 `
  -RunNames yolov8n_cbam_neck,yolov8n_cbam_neck_bifpn `
  -Refresh
```

## 5. 拉回快照归档

如果 AutoDL 上已经按旧文档保存到：

```text
/root/autodl-fs/graduation_snapshots
```

可以加 `-FromSnapshots`：

```powershell
powershell -ExecutionPolicy Bypass -File scripts\remote\autodl_fetch_results.ps1 -FromSnapshots -Refresh
```

快照包会放到：

```text
D:\Z\graduation_yolo\results\incoming\graduation_snapshots
```

## 6. 本地刷新证据口径

如果结果已经手动拷回本地，也可以只刷新本地证据：

```powershell
cd d:\Z\graduation_yolo
python scripts\eval\refresh_local_evidence.py --project-root .
```

刷新后会生成：

```text
results/tables/experiment_summary.csv
results/comparisons/compare_*.md
results/tables/local_evidence_status.md
```

## 7. 汇总口径说明

`scripts/eval/summarize_runs.py` 现在默认按最佳轮次汇总，而不是简单取 `results.csv` 最后一行。

选择规则：

1. 默认选择 `metrics/mAP50-95(B)` 最大的 epoch。
2. 如果多个 epoch 并列，选择较晚的 epoch。
3. 这与 Ultralytics 保存 `best.pt` 的 fitness 口径更一致。
4. 同时保留 `last_*` 字段，便于追溯最后一轮指标。

如果确实想恢复旧口径，可以使用：

```powershell
python scripts\eval\summarize_runs.py `
  --runs-root models `
  --output results\tables\experiment_summary_last.csv `
  --selection last
```

## 8. 回传后的验收

回传成功后，至少检查：

```powershell
Get-Content results\tables\local_evidence_status.md -TotalCount 80
```

理想状态：

1. `Visible run count` 大于 0。
2. `yolov8n_cbam_neck` 有 `best_pt`。
3. `yolov8n_cbam_neck_bifpn` 有 `best_pt`。
4. `results/comparisons/compare_yolov8n_cbam_neck_vs_yolov8n_cbam_neck_bifpn.md` 存在。
5. `results/tables/experiment_summary.csv` 中正式 run 的指标不为 0。

## 9. 下一步连接前端

本地结果拉回后，启动前端真实推理：

```powershell
cd d:\Z\graduation_yolo\frontend
python serve_local.py --infer --device cpu --imgsz 512 --open
```

如果本地有正式 `best.pt`，前端模型列表会显示对应模型为 `OK`，实验对比页会读取 `results/tables/experiment_summary.csv` 的指标。
