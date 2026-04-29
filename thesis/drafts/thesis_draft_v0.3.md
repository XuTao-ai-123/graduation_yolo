# 基于 YOLO 的水面目标检测技术研究（论文初稿 v0.3）

作者：徐涛  
学号：222210714125  
更新时间：2026-04-13

## 摘要

水面目标检测是无人水面艇自主航行、港口智能监控与水上应急救援中的核心视觉感知任务。与通用目标检测场景相比，水面环境具有强反光、倒影干扰、尺度跨度大与小目标占比高等特点，导致现有模型在复杂工况下易出现误检和漏检。  
本文以 YOLOv8n 为基线模型，围绕注意力机制、多尺度特征融合与分类损失优化进行改进设计，并构建可复现实验与评估流程。实现内容包括：ECA/CA/CBAM 注意力模块注入、BiFPN 风格融合适配、Varifocal Loss 分类损失替换、鲁棒性分组评估流程与模型导出部署接口。  
截至当前阶段，已完成 baseline、ECA、CA、CBAM 四组正式训练。统一汇总口径下，CBAM 取得最佳综合指标（mAP@0.5=0.95975，mAP@0.5:0.95=0.67269），相对基线分别提升 0.01291 和 0.00314；ECA 取得最高召回率（0.94544），但训练耗时增幅最大。结果表明，注意力机制能够有效提升模型在水面场景中的检测性能。  
后续将继续完成 Varifocal、BiFPN、对比实验与鲁棒性专项测试，并开展 ONNX/TensorRT 部署实测，形成论文级证据闭环。

关键词：水面目标检测；YOLOv8；注意力机制；消融实验；鲁棒性评估；边缘部署

## Abstract

Water-surface object detection is a key vision task for unmanned surface vehicles, smart port surveillance, and maritime emergency response. Compared with generic detection scenarios, maritime scenes contain severe reflection interference, mirror-like water backgrounds, large scale variance, and many small objects. These factors often cause false positives and missed detections.  
This thesis uses YOLOv8n as the baseline and investigates targeted improvements via attention mechanisms, multi-scale feature fusion, and classification-loss optimization. The implemented framework includes ECA/CA/CBAM attention injection, a BiFPN-style fusion adapter, Varifocal classification loss replacement, robustness-group evaluation, and deployment export interfaces.  
At the current stage, four official runs are completed (baseline, ECA, CA, CBAM). Under a unified summary protocol, CBAM delivers the best overall performance (mAP@0.5=0.95975, mAP@0.5:0.95=0.67269), improving over baseline by 0.01291 and 0.00314. ECA achieves the highest recall (0.94544) with the largest training-time increase. These findings verify the effectiveness of attention-based improvements for maritime detection.  
Future work includes full Varifocal and BiFPN ablations, broader baseline comparisons, robustness specialization, and ONNX/TensorRT deployment benchmarking.

Key words: water-surface detection; YOLOv8; attention mechanisms; ablation study; robustness evaluation; edge deployment

## 第 1 章 绪论

### 1.1 研究背景与意义

随着智慧航运、港口数字化和无人系统技术的发展，水域场景下的自动目标检测需求持续增长。传统人工巡检和雷达监测在精细视觉识别方面存在成本高、覆盖有限和响应延迟等问题。深度学习目标检测方法虽然在通用场景中已取得成熟应用，但直接迁移到水面场景时，仍面临如下困难：  
1. 光照变化剧烈，逆光、强反光与低照度并存。  
2. 水面纹理复杂，倒影和波浪纹理易引入背景误检。  
3. 目标尺度跨度大，远距离小目标特征弱。  
4. 边缘平台资源有限，精度与速度难平衡。  

因此，研究面向水面场景的 YOLO 改进方案，具有明确的工程应用价值和毕业设计研究价值。

### 1.2 研究目标

本文目标是构建一套兼顾精度、鲁棒性与可部署性的水面目标检测方案，具体包括：  
1. 建立 YOLOv8n 基线与统一训练评估流程。  
2. 验证 ECA、CA、CBAM 三类注意力机制对性能的影响。  
3. 验证 BiFPN 风格融合和 Varifocal 分类损失的增益。  
4. 构建鲁棒性分组评估流程并完成部署验证。  
5. 形成可直接用于论文撰写的实验证据链与结论链。

### 1.3 研究内容与技术路线

本文采用“基线 -> 单模块消融 -> 组合改进 -> 专项评估 -> 部署验证”的路线，逐步完成开题报告要求。  
当前阶段已完成“注意力模块消融”核心结果，后续继续推进损失函数、多尺度融合、对比实验和鲁棒性专项。

### 1.4 论文结构

1. 第 1 章：绪论，说明研究背景、目标与意义。  
2. 第 2 章：相关工作与理论基础。  
3. 第 3 章：数据集与问题分析。  
4. 第 4 章：改进方法设计。  
5. 第 5 章：实验设计与评估指标。  
6. 第 6 章：实验结果与分析。  
7. 第 7 章：系统实现与部署。  
8. 第 8 章：总结与展望。

## 第 2 章 相关工作与理论基础

### 2.1 YOLO 系列目标检测方法

YOLO 系列属于单阶段目标检测框架，具有结构紧凑、推理高效的优势。相较两阶段方法，YOLO 在实时应用中更具工程可行性。YOLOv8 在网络结构、训练策略与工程生态上更成熟，适合作为本课题基线。

### 2.2 注意力机制在检测中的应用

为增强特征表达能力，检测网络常引入注意力机制。本文使用三种轻量方案：  
1. ECA：在低额外开销下建模通道相关性。  
2. CA：通过方向编码增强位置信息表达。  
3. CBAM：结合通道和空间注意力，提升关键区域响应。  

这些机制适合用于抑制水面场景中的无关背景纹理，提高有效目标特征权重。

### 2.3 多尺度融合与损失函数优化

多尺度融合用于缓解小目标信息丢失问题；损失函数优化用于缓解类别不均衡与正负样本不均衡。本文后续实验中将验证 BiFPN 风格融合和 Varifocal Loss 在水面数据上的有效性。

## 第 3 章 数据集构建与问题分析

### 3.1 数据来源与标注口径

当前统一训练口径为 `yolo_format` 数据集：  
1. 图像总数：5490。  
2. 标注框总数：7444。  
3. 类别：ship、boat、buoy、person、dock。  
4. 划分：train 3842，val 1097，test 551。  

### 3.2 数据分布特征

数据呈现明显长尾分布：`buoy` 与 `person` 数量显著少于 `ship` 与 `boat`。此外，小目标数量相对有限，容易导致模型在小目标和困难场景上泛化不足。

### 3.3 场景难点

1. 强光反射导致边缘与纹理误激活。  
2. 倒影结构与真实目标外观相似。  
3. 远距离小目标像素占比低，特征表达弱。  
4. 不同天气与光照条件下域间差异明显。

## 第 4 章 改进方法设计

### 4.1 基线模型与总体框架

基线模型选择 YOLOv8n。本文在不改变实验主口径的前提下，使用模块化开关完成不同改进方案，保证实验可对比、可复现。

### 4.2 注意力模块注入

在 neck 关键层插入注意力模块，分别构成 `eca_neck`、`ca_neck`、`cbam_neck` 三组方案。该设计目标是以可控计算代价提升特征选择能力。

### 4.3 BiFPN 风格融合适配

在检测头前加入 BiFPN 风格融合适配结构，增强跨尺度信息交互能力，重点提升小目标表达。该部分正处于正式实验推进阶段。

### 4.4 Varifocal 分类损失

将分类损失切换为 Varifocal Loss，并保持回归分支为 YOLOv8 默认 IoU/DFL 方案，以观察分类质量建模对总体性能的影响。该部分正处于正式实验推进阶段。

## 第 5 章 实验设计

### 5.1 实验环境

1. 平台：AutoDL 云 GPU。  
2. GPU：RTX 5090。  
3. 框架：Python 3.12，PyTorch 2.8，Ultralytics 8.4.36。  

### 5.2 训练参数

1. `imgsz=640`。  
2. `batch=16`。  
3. `epochs=300`。  
4. 优化器 `SGD`，`lr0=0.01`，`momentum=0.937`，`weight_decay=0.0005`。  

### 5.3 评价指标

1. 精度指标：Precision、Recall、mAP@0.5、mAP@0.5:0.95。  
2. 效率指标：训练时长与推理速度。  
3. 后续补充：鲁棒性分组指标、部署性能指标。

### 5.4 评估口径说明

当前阶段结果采用 `experiment_summary.csv` 的统一汇总口径。终稿将补充“统一 test split + best.pt 复评”作为最终主表口径。

## 第 6 章 实验结果与分析

### 6.1 注意力消融结果

| 模型 | Precision | Recall | mAP@0.5 | mAP@0.5:0.95 | time(s) |
| --- | --- | --- | --- | --- | --- |
| yolov8n_base3 | 0.93255 | 0.91347 | 0.94684 | 0.66955 | 6237.57 |
| yolov8n_eca_neck3 | 0.92555 | 0.94544 | 0.95816 | 0.67031 | 7062.55 |
| yolov8n_ca_neck | 0.91782 | 0.94119 | 0.95859 | 0.67257 | 6604.59 |
| yolov8n_cbam_neck | 0.92414 | 0.94130 | 0.95975 | 0.67269 | 6521.45 |

### 6.2 相对基线增益分析

以 `yolov8n_base3` 为参照：  
1. ECA：`mAP@0.5 +0.01132`，`mAP@0.5:0.95 +0.00076`，`Recall +0.03197`，训练时长 `+13.23%`。  
2. CA：`mAP@0.5 +0.01175`，`mAP@0.5:0.95 +0.00302`，`Recall +0.02772`，训练时长 `+5.88%`。  
3. CBAM：`mAP@0.5 +0.01291`，`mAP@0.5:0.95 +0.00314`，`Recall +0.02783`，训练时长 `+4.55%`。  

### 6.3 阶段结论

1. 三种注意力机制均优于基线，说明注意力改进方向成立。  
2. ECA 在召回率上最强，但代价是训练耗时增加较多。  
3. CBAM 在当前口径下综合最优，具备更好的精度-效率平衡。  
4. 可将 CBAM 作为后续与 Varifocal、BiFPN 组合实验的优先候选。

### 6.4 风险与说明

CBAM 训练中出现 `adaptive_max_pool2d_backward_cuda` 非确定性警告。该警告不影响训练完成和模型可用性，但在论文中需说明“存在少量非完全确定性算子”。

### 6.5 待补充结果

1. Varifocal 正式实验结果。  
2. BiFPN 与组合模型结果。  
3. YOLOv5s/YOLOv8s 对比终表。  
4. 鲁棒性专项结果。  
5. ONNX/TensorRT 部署实测结果。

## 第 7 章 系统实现与部署

### 7.1 训练与评估流程实现

项目已实现统一训练入口、实验元数据记录、实验汇总与自动对比脚本，满足论文写作对可追溯性的要求。

### 7.2 前端展示系统

前端已具备首页、检测、历史、模型对比、鲁棒性与系统说明页面。当前版本主要用于答辩演示，后续将接入真实推理接口与真实实验数据源。

### 7.3 导出与部署

项目支持 ONNX 与 TensorRT 导出入口。下一阶段将完成真实设备部署测试并补充速度、内存与功耗数据。

## 第 8 章 总结与展望

本文已完成从开题方案到注意力消融阶段的核心闭环，验证了注意力机制在水面目标检测中的有效性。当前结果显示 CBAM 在精度与效率间更具平衡优势。  
后续将重点推进 Varifocal、BiFPN、鲁棒性专项与部署验证，完成对开题报告要求的全项闭环，并形成完整论文终稿。

## 参考文献（占位，待按学校格式统一）

[1] Redmon J, Divvala S, Girshick R, et al. You Only Look Once: Unified, Real-Time Object Detection.  
[2] Bochkovskiy A, Wang C Y, Liao H Y M. YOLOv4: Optimal Speed and Accuracy of Object Detection.  
[3] Ultralytics. YOLOv8 Documentation and Source Code.  
[4] Wang Q, Wu B, Zhu P, et al. ECA-Net: Efficient Channel Attention for Deep Convolutional Neural Networks.  
[5] Hou Q, Zhou D, Feng J. Coordinate Attention for Efficient Mobile Network Design.  
[6] Woo S, Park J, Lee J Y, et al. CBAM: Convolutional Block Attention Module.  
[7] Tan M, Pang R, Le Q V. EfficientDet: Scalable and Efficient Object Detection.  
[8] Zhang H, Wang Y, Dayoub F, et al. VarifocalNet: An IoU-aware Dense Object Detector.

## 版本记录

1. `v0.1`：基线与 ECA 初步写作。  
2. `v0.2`：加入 CA 与 CBAM 阶段结果。  
3. `v0.3`：形成完整章节结构与可直接扩展的正文稿。  

