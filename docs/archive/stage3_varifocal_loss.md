# Stage 3 Varifocal Loss（已完成复盘）

## 1. 阶段目标

本阶段用于验证“仅替换分类损失为 Varifocal”是否能够在水面场景中带来增益。  
控制变量原则：除 `cls_loss` 外，其余训练参数与基线保持一致（YOLOv8n、640、batch16、300 epoch、SGD）。

## 2. 本次正式结果快照（2026-04-13）

run：`yolov8n_varifocal3`  
配置：`cls_loss=varifocal`，`vfl_gamma=2.0`，`vfl_alpha=0.75`

| 模型 | cls_loss | Precision | Recall | mAP50 | mAP50-95 | time(s) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| yolov8n_base3 | bce | 0.93255 | 0.91347 | 0.94684 | 0.66955 | 6237.57 |
| yolov8n_cbam_neck | bce | 0.92414 | 0.94130 | 0.95975 | 0.67269 | 6521.45 |
| yolov8n_varifocal3 | varifocal | 0.57191 | 0.50333 | 0.45978 | 0.33094 | 6470.35 |

关键对比：

1. `Varifocal vs Base3`：  
`delta_precision=-0.36064`，`delta_recall=-0.41014`，`delta_mAP50=-0.48706`，`delta_mAP50-95=-0.33861`，`delta_time=+3.73%`。  
2. `Varifocal vs CBAM`：  
`delta_precision=-0.35223`，`delta_recall=-0.43797`，`delta_mAP50=-0.49997`，`delta_mAP50-95=-0.34175`。

结论：当前配置下 Varifocal 显著退化，不进入主线最佳方案。

## 3. 类别级现象（best.pt 验证）

| class | P | R | mAP50 | mAP50-95 |
| --- | ---: | ---: | ---: | ---: |
| ship | 0.539 | 0.796 | 0.639 | 0.522 |
| boat | 0.427 | 0.592 | 0.519 | 0.364 |
| buoy | 1.000 | 0.000 | 0.215 | 0.0922 |
| person | 0.238 | 0.465 | 0.234 | 0.163 |
| dock | 0.652 | 0.672 | 0.683 | 0.514 |

低频类别（`buoy/person`）退化最明显。

## 4. 日志异常信号

从 `experiment_summary.csv` 可见：  
1. `train_cls_loss ≈ 7e-05`。  
2. `val_cls_loss ≈ 2.17457`。  

训练与验证分类损失尺度差异显著，提示当前 VFL 监督构造或参数可能与本任务不匹配。

## 5. 阶段结论（用于论文）

1. 注意力方案（ECA/CA/CBAM）有效结论不变。  
2. Varifocal 在当前实现与参数下为“负结果成立”。  
3. 论文主线暂定为 `CBAM + BCE`，Varifocal 写入消融负案例与有效性威胁章节。

## 6. AutoDL 存档命令

```bash
cd /root/autodl-tmp/graduation_yolo
SNAPSHOT_ID="2026-04-13_stage3_varifocal"
SNAPSHOT_ROOT="/root/autodl-fs/graduation_snapshots/${SNAPSHOT_ID}"
mkdir -p "${SNAPSHOT_ROOT}"

cp -r runs/detect/outputs/yolov8n_varifocal3 "${SNAPSHOT_ROOT}/"
cp -f outputs/experiment_summary.csv "${SNAPSHOT_ROOT}/"
cp -f outputs/compare_yolov8n_base3_vs_yolov8n_varifocal3.md "${SNAPSHOT_ROOT}/" 2>/dev/null || true
cp -f outputs/compare_yolov8n_cbam_neck_vs_yolov8n_varifocal3.md "${SNAPSHOT_ROOT}/" 2>/dev/null || true

tar -czf "${SNAPSHOT_ROOT}.tar.gz" -C "/root/autodl-fs/graduation_snapshots" "${SNAPSHOT_ID}"
echo "snapshot saved: ${SNAPSHOT_ROOT}"
```

## 7. 下一步建议（若继续保留 VFL 支线）

1. 保持同一数据划分，做小规模参数网格：`gamma={1.5,2.0,2.5}`，`alpha={0.25,0.5,0.75}`。  
2. 复核质量标签构造与归一化流程。  
3. 将 VFL 只作为支线，主线先推进 `CBAM + BiFPN`。
