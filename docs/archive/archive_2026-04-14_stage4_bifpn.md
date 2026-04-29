# 阶段存档（2026-04-14，Stage4 BiFPN）

## 1. 存档范围

本存档记录 BiFPN 主线阶段新增结果：

- `yolov8n_cbam_neck_bifpn`

并与 `yolov8n_base3`、`yolov8n_cbam_neck` 做同口径对比。

## 2. 关键结果快照（experiment_summary 口径）

| 模型 | Precision | Recall | mAP50 | mAP50-95 | time(s) |
| --- | ---: | ---: | ---: | ---: | ---: |
| yolov8n_base3 | 0.93255 | 0.91347 | 0.94684 | 0.66955 | 6237.57 |
| yolov8n_cbam_neck | 0.92414 | 0.94130 | 0.95975 | 0.67269 | 6521.45 |
| yolov8n_cbam_neck_bifpn | 0.90333 | 0.93733 | 0.94901 | 0.67664 | 6347.95 |

`yolov8n_cbam_neck_bifpn` 相对 `yolov8n_base3`：

- `delta_precision = -0.02922`
- `delta_recall = +0.02386`
- `delta_mAP50 = +0.00217`
- `delta_mAP50_95 = +0.00709`
- `delta_time_seconds = +110.38`（+1.77%）

`yolov8n_cbam_neck_bifpn` 相对 `yolov8n_cbam_neck`：

- `delta_precision = -0.02081`
- `delta_recall = -0.00397`
- `delta_mAP50 = -0.01074`
- `delta_mAP50_95 = +0.00395`
- `delta_time_seconds = -173.50`（-2.66%）

阶段结论：BiFPN 提升高阈值综合指标（mAP50-95），但牺牲 mAP50 与 Precision，应与 CBAM 共同进入终版候选。

## 3. 训练日志说明

日志出现：

`adaptive_max_pool2d_backward_cuda does not have a deterministic implementation`

该提示为确定性警告，不影响本次结果有效性；论文需标注复现边界。

## 4. AutoDL 备份命令

```bash
cd /root/autodl-tmp/graduation_yolo
SNAPSHOT_ID="2026-04-14_stage4_bifpn"
SNAPSHOT_ROOT="/root/autodl-fs/graduation_snapshots/${SNAPSHOT_ID}"
mkdir -p "${SNAPSHOT_ROOT}"

cp -r runs/detect/outputs/yolov8n_cbam_neck_bifpn "${SNAPSHOT_ROOT}/"
cp -f outputs/experiment_summary.csv "${SNAPSHOT_ROOT}/" 2>/dev/null || true
cp -f outputs/compare_yolov8n_base3_vs_yolov8n_cbam_neck_bifpn.md "${SNAPSHOT_ROOT}/" 2>/dev/null || true
cp -f outputs/compare_yolov8n_cbam_neck_vs_yolov8n_cbam_neck_bifpn.md "${SNAPSHOT_ROOT}/" 2>/dev/null || true

tar -czf "${SNAPSHOT_ROOT}.tar.gz" -C "/root/autodl-fs/graduation_snapshots" "${SNAPSHOT_ID}"
echo "snapshot saved: ${SNAPSHOT_ROOT}"
```

## 5. 下一步

1. 做统一 test split 复评，比较 `CBAM` 与 `CBAM+BiFPN`。  
2. 运行鲁棒性分组评估，观察双候选在复杂场景下的差异。  
3. 结合部署时延与显存占用完成终版模型选择。  
