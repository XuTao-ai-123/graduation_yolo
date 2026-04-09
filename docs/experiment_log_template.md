# 毕设实验记录模板

## 1. 当前数据集画像

- 数据总量：5490 张图像，7444 个标注框
- 划分情况：train 3842 / val 1097 / test 551
- 类别分布：ship 3517，boat 2497，dock 928，person 410，buoy 92
- 目标尺寸分桶（按 640 输入估算）：small 602，medium 2163，large 4679
- 重点风险：`buoy` 和 `person` 样本偏少，小目标占比较低但仍是核心难点

## 2. 基线实验主表

| Run ID | 模型初始化 | 改进模块 | 训练参数 | mAP@0.5 | mAP@0.5:0.95 | Precision | Recall | Params | FLOPs | FPS | 备注 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| yolov8n_base | yolov8n.pt | 无 | 640 / 300epoch / batch16 / SGD |  |  |  |  |  |  |  | 基线 |

## 3. 消融实验表

| Run ID | 基线 | 注意力 | 多尺度融合 | 损失函数 | 数据增强 | mAP@0.5 | mAP@0.5:0.95 | Precision | Recall | 备注 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| base | √ | - | - | - | - |  |  |  |  |  |
| eca_neck | √ | ECA(neck) | - | - | - |  |  |  |  | 第一组消融 |
| eca_backbone_neck | √ | ECA(backbone+neck) | - | - | - |  |  |  |  | 第二组消融 |
| bifpn_detect | √ | - | BiFPN-style detect adapter | - | - |  |  |  |  | 第三组消融 |
| eca_neck_bifpn_detect | √ | ECA(neck) | BiFPN-style detect adapter | - | - |  |  |  |  | 组合实验 |

## 4. 对比实验表

| 模型 | 输入尺寸 | Params | FLOPs | mAP@0.5 | mAP@0.5:0.95 | Precision | Recall | FPS | 备注 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SSD |  |  |  |  |  |  |  |  |  |
| Faster R-CNN |  |  |  |  |  |  |  |  |  |
| YOLOv5s |  |  |  |  |  |  |  |  |  |
| YOLOv8s |  |  |  |  |  |  |  |  |  |
| YOLOv8n_base | 640 |  |  |  |  |  |  |  |  |
| YOLOv8n_eca | 640 |  |  |  |  |  |  |  |  |

## 5. 鲁棒性分组测试表

| 模型 | 场景分组 | mAP@0.5 | Recall | 主要现象 | 备注 |
| --- | --- | --- | --- | --- | --- |
| YOLOv8n_base | 强光 |  |  |  |  |
| YOLOv8n_base | 弱光 |  |  |  |  |
| YOLOv8n_base | 逆光 |  |  |  |  |
| YOLOv8n_base | 雨雾 |  |  |  |  |
| YOLOv8n_base | 小目标 |  |  |  |  |
| YOLOv8n_eca | 强光 |  |  |  |  |
| YOLOv8n_eca | 弱光 |  |  |  |  |
| YOLOv8n_eca | 逆光 |  |  |  |  |
| YOLOv8n_eca | 雨雾 |  |  |  |  |
| YOLOv8n_eca | 小目标 |  |  |  |  |

## 6. 单次实验日志建议

| 字段 | 建议内容 |
| --- | --- |
| 日期 | 2026-04-04 |
| Run ID | 例如 `yolov8n_eca_neck_e300` |
| 目标 | 基线 / 消融 / 对比 / 鲁棒性 |
| 数据 | 是否使用全量数据，是否使用过滤或增广 |
| 核心改动 | 哪些层加入了模块，哪些超参数改了 |
| 结果概述 | 核心指标和最明显的改善点 |
| 问题记录 | 训练不稳定、过拟合、类别偏置等 |
| 下一步 | 保留 / 放弃 / 继续优化 |
