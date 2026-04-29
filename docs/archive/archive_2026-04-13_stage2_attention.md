# 阶段存档（2026-04-13，Stage2 Attention）

## 1. 存档范围

本存档记录注意力消融阶段新增结果：

- `yolov8n_ca_neck`
- `yolov8n_cbam_neck`

并与既有 `yolov8n_base3`、`yolov8n_eca_neck3` 形成阶段矩阵。

## 2. 同口径关键结果（experiment_summary 口径）

| 模型 | Precision | Recall | mAP50 | mAP50-95 | 备注 |
| --- | --- | --- | --- | --- | --- |
| yolov8n_ca_neck | 0.91782 | 0.94119 | 0.95859 | 0.67257 | 300 epoch 完成 |
| yolov8n_cbam_neck | 0.92414 | 0.94130 | 0.95975 | 0.67269 | EarlyStop 于 289/300，best 在 189 epoch |

当前观察：在注意力三种方案中，`CBAM` 在同口径下的 `mAP50` 与 `mAP50-95` 均为最高。

## 3. 训练警告说明（已记录）

日志中出现：

`adaptive_max_pool2d_backward_cuda does not have a deterministic implementation`

含义：

- 这是 PyTorch 在“开启 deterministic + warn_only”时的警告；
- 不是训练失败，不影响本次结果可用性；
- 该警告通常由 CBAM 相关池化反向路径触发。

处理建议：

1. 当前阶段可保留该警告，继续按既定流程完成实验矩阵。  
2. 如需严格可复现声明，可在论文实验设置中注明“存在少量算子非完全确定性实现”。  
3. 若后续要强制完全确定性，需要额外约束算子或替换相关模块实现。

## 4. AutoDL 备份命令（Stage2）

```bash
cd /root/autodl-tmp/graduation_yolo
SNAPSHOT_ID="2026-04-13_stage2_attention"
SNAPSHOT_ROOT="/root/autodl-fs/graduation_snapshots/${SNAPSHOT_ID}"
mkdir -p "${SNAPSHOT_ROOT}"

cp -r runs/detect/outputs/yolov8n_ca_neck "${SNAPSHOT_ROOT}/"
cp -r runs/detect/outputs/yolov8n_cbam_neck "${SNAPSHOT_ROOT}/"
cp -f outputs/experiment_summary.csv "${SNAPSHOT_ROOT}/" 2>/dev/null || true
cp -f outputs/compare_yolov8n_base3_vs_yolov8n_ca_neck.md "${SNAPSHOT_ROOT}/" 2>/dev/null || true
cp -f outputs/compare_yolov8n_base3_vs_yolov8n_cbam_neck.md "${SNAPSHOT_ROOT}/" 2>/dev/null || true

tar -czf "${SNAPSHOT_ROOT}.tar.gz" -C "/root/autodl-fs/graduation_snapshots" "${SNAPSHOT_ID}"
echo "snapshot saved: ${SNAPSHOT_ROOT}"
```

## 5. 下一阶段

1. 汇总并固定注意力矩阵结论（base / eca / ca / cbam）。  
2. 进入 `Varifocal` 与 `BiFPN` 主线实验。  
3. 基于最新权重做鲁棒性分组评估。
