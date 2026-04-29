# 阶段存档（2026-04-13，Stage3 Varifocal）

## 1. 存档范围

本存档记录损失函数消融阶段新增结果：

- `yolov8n_varifocal3`

并与既有 `yolov8n_base3`、`yolov8n_cbam_neck` 做同口径对比。

## 2. 关键结果快照（experiment_summary 口径）

| 模型 | cls_loss | Precision | Recall | mAP50 | mAP50-95 | time(s) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| yolov8n_base3 | bce | 0.93255 | 0.91347 | 0.94684 | 0.66955 | 6237.57 |
| yolov8n_cbam_neck | bce | 0.92414 | 0.94130 | 0.95975 | 0.67269 | 6521.45 |
| yolov8n_varifocal3 | varifocal | 0.57191 | 0.50333 | 0.45978 | 0.33094 | 6470.35 |

`yolov8n_varifocal3` 相对 `yolov8n_base3`：

- `delta_precision = -0.36064`
- `delta_recall = -0.41014`
- `delta_mAP50 = -0.48706`
- `delta_mAP50_95 = -0.33861`
- `delta_time_seconds = +232.78`（+3.73%）

阶段结论：Varifocal 在当前实现与参数下显著退化，不纳入主线最优配置。

## 3. 类别级日志摘录（best.pt 验证）

| 类别 | P | R | mAP50 | mAP50-95 |
| --- | ---: | ---: | ---: | ---: |
| ship | 0.539 | 0.796 | 0.639 | 0.522 |
| boat | 0.427 | 0.592 | 0.519 | 0.364 |
| buoy | 1.000 | 0.000 | 0.215 | 0.0922 |
| person | 0.238 | 0.465 | 0.234 | 0.163 |
| dock | 0.652 | 0.672 | 0.683 | 0.514 |

备注：`buoy/person` 类别退化尤为明显。

## 4. AutoDL 备份命令

```bash
cd /root/autodl-tmp/graduation_yolo
SNAPSHOT_ID="2026-04-13_stage3_varifocal"
SNAPSHOT_ROOT="/root/autodl-fs/graduation_snapshots/${SNAPSHOT_ID}"
mkdir -p "${SNAPSHOT_ROOT}"

cp -r runs/detect/outputs/yolov8n_varifocal3 "${SNAPSHOT_ROOT}/"
cp -f outputs/experiment_summary.csv "${SNAPSHOT_ROOT}/" 2>/dev/null || true
cp -f outputs/compare_yolov8n_base3_vs_yolov8n_varifocal3.md "${SNAPSHOT_ROOT}/" 2>/dev/null || true
cp -f outputs/compare_yolov8n_cbam_neck_vs_yolov8n_varifocal3.md "${SNAPSHOT_ROOT}/" 2>/dev/null || true

tar -czf "${SNAPSHOT_ROOT}.tar.gz" -C "/root/autodl-fs/graduation_snapshots" "${SNAPSHOT_ID}"
echo "snapshot saved: ${SNAPSHOT_ROOT}"
```

## 5. 下一步

1. 主线切回 `CBAM + BCE`，推进 BiFPN 组合实验。  
2. Varifocal 作为支线单独调参，不阻塞主线进度。  
3. 论文中保留该负向结果，作为“方法边界与有效性威胁”证据。  
