# 阶段存档（2026-04-12，Stage1）

## 1. 存档目的

本文件用于固定当前里程碑状态，避免后续继续训练时覆盖或混淆阶段性结论。  
存档对象为 AutoDL 上已完成的 `stage1` 结果（`yolov8n_base3` 与 `yolov8n_eca_neck3`）。

## 2. 数据与环境快照

- 代码目录：`/root/autodl-tmp/graduation_yolo`
- 数据目录：`/root/autodl-tmp/data/yolo_format`
- GPU：NVIDIA GeForce RTX 5090 (32GB)
- 数据规模：5490 images / 7444 boxes / 5 classes
- 划分：train 3842 / val 1097 / test 551

## 3. 阶段结果快照（来自终端输出与 summary）

| run_name | attention | imgsz | batch | epochs | precision | recall | mAP50 | mAP50-95 | time(s) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| yolov8n_base3 | none | 640 | 16 | 300 | 0.93255 | 0.91347 | 0.94684 | 0.66955 | 6237.57 |
| yolov8n_eca_neck3 | eca_neck | 640 | 16 | 300 | 0.92555 | 0.94544 | 0.95816 | 0.67031 | 7062.55 |

ECA 相对 Base 的变化：

- `delta_precision = -0.00700`
- `delta_recall = +0.03197`
- `delta_mAP50 = +0.01132`
- `delta_mAP50_95 = +0.00076`
- `delta_time_seconds = +824.98`

备注：训练日志中 `best.pt` 验证输出曾出现 `mAP50=0.962, mAP50-95=0.679`。  
当前 `experiment_summary.csv` 取的是 `results.csv` 最后一行口径。

## 4. AutoDL 文件级备份建议（立即执行）

```bash
cd /root/autodl-tmp/graduation_yolo
SNAPSHOT_ID="2026-04-12_stage1_base3_eca3"
SNAPSHOT_ROOT="/root/autodl-fs/graduation_snapshots/${SNAPSHOT_ID}"
mkdir -p "${SNAPSHOT_ROOT}"

cp -r runs/detect/outputs/yolov8n_base3 "${SNAPSHOT_ROOT}/"
cp -r runs/detect/outputs/yolov8n_eca_neck3 "${SNAPSHOT_ROOT}/"
cp -f outputs/experiment_summary.csv "${SNAPSHOT_ROOT}/"
cp -f outputs/compare_yolov8n_base3_vs_yolov8n_eca_neck3.md "${SNAPSHOT_ROOT}/"

tar -czf "${SNAPSHOT_ROOT}.tar.gz" -C "/root/autodl-fs/graduation_snapshots" "${SNAPSHOT_ID}"
echo "snapshot saved to: ${SNAPSHOT_ROOT} and ${SNAPSHOT_ROOT}.tar.gz"
```

## 5. 下一步执行顺序（存档后）

1. 跑 `stage2_ca`，生成 Base vs CA。
2. 跑 `stage2_cbam`，生成 Base vs CBAM。
3. 汇总注意力矩阵，选出注意力最优模型。
4. 进入 `varifocal` 与 `bifpn_detect` 正式对比。
