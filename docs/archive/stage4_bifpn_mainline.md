# Stage4：BiFPN 主线实验（CBAM + BCE）

## 1. 目标

在已确认 `CBAM` 有效、`Varifocal` 当前退化的前提下，本阶段主线改为：

- 以 `yolov8n_cbam_neck` 为参考；
- 验证在 `BCE` 不变时，引入 `bifpn_detect` 是否继续带来增益；
- 得到 `CBAM` 与 `CBAM+BiFPN` 的直接对比结论。

## 2. 一键命令（推荐）

```bash
cd /root/autodl-tmp/graduation_yolo
bash scripts/autodl_train.sh stage4_bifpn
```

该命令会自动完成：

1. 环境与数据体检（`autodl_doctor.sh`）。  
2. 训练 `yolov8n_cbam_neck_bifpn`。  
3. 刷新 `outputs/experiment_summary.csv`。  
4. 生成两份对比报告：  
`compare_yolov8n_base3_vs_yolov8n_cbam_neck_bifpn.md` 与  
`compare_yolov8n_cbam_neck_vs_yolov8n_cbam_neck_bifpn.md`。

## 3. 默认对比对象

脚本默认使用：

- `BASE_RUN=yolov8n_base3`
- `CBAM_RUN=yolov8n_cbam_neck`
- `BIFPN_RUN=yolov8n_cbam_neck_bifpn`

如需重跑避免重名，可覆盖运行名：

```bash
cd /root/autodl-tmp/graduation_yolo
BIFPN_RUN=yolov8n_cbam_neck_bifpn_r1 bash scripts/autodl_train.sh stage4_bifpn
```

如需改基线名也可一起覆盖：

```bash
cd /root/autodl-tmp/graduation_yolo
BASE_RUN=yolov8n_base3 CBAM_RUN=yolov8n_cbam_neck BIFPN_RUN=yolov8n_cbam_neck_bifpn_r2 \
  bash scripts/autodl_train.sh stage4_bifpn
```

## 4. 建议判定规则

以 `CBAM` 为主参照，优先看 `mAP50-95` 与 `Recall`：

1. 若 `mAP50-95` 提升且训练耗时可接受（例如 < 10% 增幅），可进入主线最佳配置。  
2. 若 `mAP50-95` 持平但 `Recall` 提升，可作为“召回优先”备选。  
3. 若精度与召回均下降，则保留 `CBAM` 单模型为主线。

## 5. 实验后补充动作

```bash
cd /root/autodl-tmp/graduation_yolo
python scripts/summarize_runs.py --runs-root runs/detect/outputs --output outputs/experiment_summary.csv
python scripts/compare_runs.py --summary outputs/experiment_summary.csv --baseline yolov8n_cbam_neck --candidate yolov8n_cbam_neck_bifpn --output outputs/compare_yolov8n_cbam_neck_vs_yolov8n_cbam_neck_bifpn.md
```

建议与阶段存档一起保存到 `autodl-fs`，避免后续覆盖。

## 6. 本次正式结果（2026-04-14）

| 模型 | Precision | Recall | mAP50 | mAP50-95 | time(s) |
| --- | ---: | ---: | ---: | ---: | ---: |
| yolov8n_base3 | 0.93255 | 0.91347 | 0.94684 | 0.66955 | 6237.57 |
| yolov8n_cbam_neck | 0.92414 | 0.94130 | 0.95975 | 0.67269 | 6521.45 |
| yolov8n_cbam_neck_bifpn | 0.90333 | 0.93733 | 0.94901 | 0.67664 | 6347.95 |

相对 `CBAM`：

- `mAP50-95 +0.00395`
- `mAP50 -0.01074`
- `Precision -0.02081`
- `Recall -0.00397`
- `time -173.50s`（约 `-2.66%`）

阶段判断：

1. BiFPN 对高阈值综合指标有提升。  
2. BiFPN 会牺牲 mAP50 与 Precision。  
3. 当前应保留 `CBAM` 与 `CBAM+BiFPN` 双候选，进入统一 test split 与鲁棒性评估后最终定版。  

## 7. 训练警告说明

日志中的以下警告：

`adaptive_max_pool2d_backward_cuda does not have a deterministic implementation`

属于 PyTorch 确定性提示，不是训练失败。  
本次结果可用，但论文中需注明“存在部分算子非完全确定性实现”。
