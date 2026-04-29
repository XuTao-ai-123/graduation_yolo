# 基于 YOLO 的水面目标检测技术研究（论文初稿 v0.1）

作者：徐涛  
学号：222210714125  
更新时间：2026-04-12

## 摘要

水面目标检测是无人水面艇自主航行、港口智能监控与水上应急救援中的关键视觉感知环节。针对水面场景中小目标占比高、倒影与反光干扰强、光照变化剧烈等问题，本文以 YOLOv8n 为基线，围绕注意力机制、特征融合与损失函数优化开展改进研究，并构建面向毕业设计场景的可复现实验流程。  
在方法上，本文实现了 ECA/CA/CBAM 注意力模块注入、BiFPN 风格检测前融合结构与 Varifocal 分类损失替换，同时构建了鲁棒性分组评估与工程化导出流程。  
当前阶段已完成基线模型与 ECA 模型的正式训练。实验结果显示，在相同训练设置下，ECA 模型相较基线在 mAP@0.5 上提升 1.132 个百分点（0.94684 -> 0.95816），在 Recall 上提升 3.197 个百分点（0.91347 -> 0.94544），表明轻量注意力机制对水面场景目标召回具有积极作用。  
本文后续将继续完成 CA、CBAM、Varifocal、BiFPN、半监督与鲁棒性专项实验，形成完整消融矩阵与对比结论，并开展 ONNX/TensorRT 部署验证，为水面目标检测的工程落地提供可参考方案。

关键词：水面目标检测；YOLOv8；注意力机制；多尺度融合；鲁棒性评估；边缘部署

## Abstract

Water-surface object detection is a core vision task for unmanned surface vehicles, port surveillance, and emergency response. This work targets typical maritime challenges, including small-object dominance, reflection interference, and severe illumination changes. We use YOLOv8n as the baseline and build a reproducible research pipeline around attention modules, feature fusion, and loss-function optimization.  
The implemented framework includes ECA/CA/CBAM attention injection, a BiFPN-style fusion adapter before detection heads, Varifocal classification loss replacement, robustness-group evaluation, and engineering export tools.  
At the current stage, official runs for the baseline and ECA variants are completed. Under the same training setup, the ECA model improves mAP@0.5 by 1.132 points (0.94684 to 0.95816) and Recall by 3.197 points (0.91347 to 0.94544), indicating clear gains in water-surface detection recall.  
Future work will complete full ablation and comparison experiments (CA/CBAM/Varifocal/BiFPN/semi-supervised), followed by ONNX/TensorRT deployment benchmarks for practical edge deployment.

Key words: water-surface detection; YOLOv8; attention mechanism; multi-scale fusion; robustness evaluation; edge deployment

## 第 1 章 绪论

### 1.1 研究背景

随着无人平台与智慧港航的发展，水面目标检测对实时性、准确性和鲁棒性提出了更高要求。与通用街景检测不同，水面场景存在明显的域特征：  
1. 目标尺度跨度大，远距离小目标比例高；  
2. 倒影、反光、波浪纹理带来复杂背景噪声；  
3. 光照变化明显，逆光、弱光和雾雨天气频繁出现；  
4. 边缘设备部署受算力与功耗约束。

### 1.2 研究问题

本文聚焦以下问题：  
1. 如何在尽量不显著增加计算成本的前提下提升小目标与复杂背景下的检测性能；  
2. 如何构建可复现、可对比、可追溯的实验流程，支撑论文级结论；  
3. 如何将模型训练结果与演示系统、部署验证形成闭环。

### 1.3 研究目标与内容

围绕开题报告，本文主要内容包括：  
1. 以 YOLOv8n 为基线完成正式训练与评估；  
2. 进行注意力模块消融（ECA/CA/CBAM）；  
3. 进行 BiFPN 风格多尺度融合实验；  
4. 进行 Varifocal 分类损失替换实验；  
5. 进行对比实验（YOLOv5s、YOLOv8s 及其他主流方法）；  
6. 开展鲁棒性分组测试与部署验证。

### 1.4 当前阶段贡献

截至 2026-04-12，本文阶段性贡献为：  
1. 完成训练脚手架与模块化改造代码；  
2. 完成 base 与 ECA 的正式训练并获得可引用指标；  
3. 建立了实验汇总、结果对比与阶段存档机制。

## 第 2 章 相关技术基础

### 2.1 YOLOv8 检测框架

YOLOv8 属于单阶段目标检测方法，具备端到端训练与较高推理效率，适合作为水面场景工程化基线。本文采用 YOLOv8n 作为主基线模型，在控制参数量和推理开销的前提下进行改进。

### 2.2 注意力机制

本文重点研究三类轻量注意力：  
1. ECA：通过局部跨通道交互建模通道权重；  
2. CA：将位置信息编码进通道注意力，提升空间敏感性；  
3. CBAM：联合通道与空间注意力，增强关键特征响应。  
三者均用于缓解水面反光、倒影和纹理噪声带来的干扰。

### 2.3 多尺度特征融合

针对小目标易漏检问题，本文实现 BiFPN 风格融合适配器，增强跨层特征交互能力，以提高远距离目标的可分辨性。

### 2.4 分类损失优化

针对正负样本不均衡，本文实现 Varifocal Loss 替换分类损失，回归分支保持 YOLOv8 默认 IoU/DFL 设计，以保证定位稳定性。

## 第 3 章 方法设计

### 3.1 总体框架

本文方法以 YOLOv8n 为主干，采用“模块化逐项消融”的实验策略：  
1. Baseline（无改动）；  
2. 注意力模块消融（ECA/CA/CBAM）；  
3. BiFPN 融合实验；  
4. Varifocal 分类损失实验；  
5. 组合策略对比与鲁棒性分组评估。

### 3.2 注意力注入策略

当前代码实现支持在 neck 或 backbone+neck 层注入注意力模块，并通过统一参数入口管理，保证实验可重复与可比较。

### 3.3 BiFPN 风格融合策略

在检测头前引入 BiFPN 风格融合适配结构，对多尺度特征进行加权融合，以增强小目标与跨尺度目标的表示能力。

### 3.4 损失函数替换策略

分类分支可在 BCE 与 Varifocal 间切换，支持 `gamma`、`alpha` 参数设置。该策略用于验证分类质量估计机制在水面场景中的适配性。

## 第 4 章 实验设计与阶段性结果

### 4.1 实验设置

数据集口径：`yolo_format`（5490 images，7444 boxes，5 classes）。  
训练配置：`imgsz=640`，`batch=16`，`epochs=300`，`SGD`，`lr0=0.01`，`momentum=0.937`，`weight_decay=0.0005`。  
评价指标：Precision、Recall、mAP@0.5、mAP@0.5:0.95。

### 4.2 Stage1 正式结果（Base vs ECA）

| 模型 | Precision | Recall | mAP@0.5 | mAP@0.5:0.95 | 训练时长(s) |
| --- | --- | --- | --- | --- | --- |
| yolov8n_base3 | 0.93255 | 0.91347 | 0.94684 | 0.66955 | 6237.57 |
| yolov8n_eca_neck3 | 0.92555 | 0.94544 | 0.95816 | 0.67031 | 7062.55 |

相对提升（ECA - Base）：  
1. mAP@0.5：+0.01132；  
2. mAP@0.5:0.95：+0.00076；  
3. Recall：+0.03197；  
4. Precision：-0.00700。  

阶段结论：ECA 在当前数据集上对召回提升明显，同时带来小幅精度波动与训练耗时上升，符合“以召回换取复杂场景检出能力”的预期。

### 4.3 结果分析

从当前结果看，轻量注意力模块有助于改善漏检问题，尤其在复杂背景下可能更稳定。  
但由于类别分布长尾（`buoy/person` 样本偏少）与小目标比例有限，后续仍需结合鲁棒性分组和类别级分析，避免仅凭总体 mAP 得出过度结论。

### 4.4 尚未完成的实验项

1. CA/CBAM 正式结果与注意力矩阵结论；  
2. Varifocal 与 BiFPN 正式消融；  
3. YOLOv5s/YOLOv8s 及其他对比基线完整表；  
4. 鲁棒性专项（强光/弱光/逆光/雨雾/小目标）正式评估；  
5. ONNX/TensorRT 真实设备部署实测。

## 第 5 章 结论与后续工作

本文已完成从开题方案到可运行代码与阶段性正式结果的第一轮闭环。  
目前最核心进展是：相较基线，ECA 在保持总体精度水平的同时显著提升 Recall，说明该改进方向在水面场景具有可行性。  

后续工作重点：  
1. 完成注意力、融合、损失函数三条主线的完整消融矩阵；  
2. 完成对比实验与鲁棒性分组测试，形成论文主表与结论链；  
3. 完成模型导出与边缘部署实测，支撑工程应用章节。

---

## 初稿说明

本稿为 v0.1 阶段稿，已写入当前可确认的正式结果。  
后续每次完成新实验，优先更新第 4 章表格与结论，再扩展相关章节图表与文献引用。
