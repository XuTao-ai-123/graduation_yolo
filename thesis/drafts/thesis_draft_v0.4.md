# 基于 YOLO 的水面目标检测技术研究（论文初稿 v0.4）

作者：徐涛  
学号：222210714125  
更新时间：2026-04-13

## 摘要

水面目标检测是无人水面艇自主航行、港口智能监控与水上应急救援中的核心视觉感知任务。受强反光、倒影干扰、尺度跨度大和小目标占比高等因素影响，通用目标检测模型在水域场景中常出现误检和漏检。本文以 YOLOv8n 为基线，围绕注意力机制、多尺度特征融合与损失函数优化进行改进研究，构建可复现实验流程，并实现 ECA/CA/CBAM 注意力注入、BiFPN 风格融合、Varifocal Loss 替换及鲁棒性分组评估工具链。  
当前已完成 baseline、ECA、CA、CBAM 四组正式实验。统一汇总口径下，CBAM 获得最优综合表现（mAP@0.5=0.95975，mAP@0.5:0.95=0.67269），ECA 获得最高召回率（0.94544）。结果表明，注意力机制对水面场景目标检测具有稳定增益。后续将继续完成 Varifocal、BiFPN、对比实验、鲁棒性专项与部署实测，形成论文级证据闭环。

关键词：水面目标检测；YOLOv8；注意力机制；多尺度融合；鲁棒性评估；边缘部署

## Abstract

Water-surface object detection is a critical vision task for unmanned surface vehicles, smart port surveillance, and maritime emergency response. Due to severe reflections, mirror-like backgrounds, large scale variance, and numerous small objects, generic detection models often produce false positives and missed detections in maritime scenes. This thesis uses YOLOv8n as the baseline and studies targeted improvements with attention mechanisms, multi-scale feature fusion, and loss optimization. The implemented framework includes ECA/CA/CBAM attention injection, a BiFPN-style fusion adapter, Varifocal classification loss replacement, and robustness-group evaluation tools.  
At the current stage, four official runs (baseline, ECA, CA, and CBAM) are completed. Under a unified summary protocol, CBAM achieves the best overall performance (mAP@0.5=0.95975, mAP@0.5:0.95=0.67269), while ECA achieves the highest recall (0.94544). These findings validate the effectiveness of attention-based optimization for maritime object detection. Future work will complete Varifocal and BiFPN ablations, broader comparisons, robustness specialization, and deployment benchmarking for a full thesis-level evidence chain.

Key words: water-surface detection; YOLOv8; attention mechanisms; multi-scale fusion; robustness evaluation; edge deployment

## 第 1 章 绪论

### 1.1 研究背景

随着智慧航运和无人系统发展，水域场景目标检测在工程应用中的重要性持续提升。相比陆地交通场景，水面环境具有更复杂的成像干扰，传统视觉算法难以满足实时性与准确性要求。深度学习方法虽然显著提升了检测性能，但面对反光、倒影、小目标和跨天气域偏移时仍有明显性能下降。

### 1.2 研究目标

本文旨在构建一套面向水面场景的 YOLO 改进方案，兼顾检测精度、鲁棒性与工程可部署性。核心目标包括：  
1. 建立 YOLOv8n 基线与统一评估流程。  
2. 验证 ECA/CA/CBAM 注意力机制的效果。  
3. 验证 BiFPN 与 Varifocal 的增益。  
4. 建立鲁棒性分组评估与部署验证链路。  
5. 形成可直接支撑毕业论文结论的实验闭环。

### 1.3 论文结构

1. 第 1 章：绪论。  
2. 第 2 章：相关工作与理论基础。  
3. 第 3 章：数据集与问题分析。  
4. 第 4 章：改进方法设计。  
5. 第 5 章：实验设计。  
6. 第 6 章：实验结果与分析。  
7. 第 7 章：系统实现与部署。  
8. 第 8 章：总结与展望。

## 第 2 章 相关工作与理论基础（扩写版）

### 2.1 目标检测方法演进

目标检测方法大体经历“手工特征 -> 两阶段检测 -> 单阶段检测 -> 端到端实时检测”四个阶段。  
两阶段方法以 R-CNN、Fast R-CNN、Faster R-CNN 为代表，精度较高但推理速度受限，难以直接满足实时应用需求。  
单阶段方法通过密集预测显著提高速度，SSD 和 RetinaNet 形成了较成熟的工程路径。YOLO 系列在单阶段路线中持续演进，兼顾速度与精度，成为实时检测的主流方案之一。

### 2.2 YOLO 系列技术脉络

YOLOv1 提出统一回归范式，显著提升推理效率。YOLOv3 通过多尺度预测增强了小目标检测能力。YOLOv4 与 YOLOv5 在工程化训练策略、骨干与颈部结构方面进一步增强，推动了实际部署应用。YOLOv8 在任务解耦、训练配置、工程易用性方面继续优化，形成较高的可复现性和扩展性。  
对于毕业设计场景，YOLOv8n 在参数规模、速度和改造灵活性之间具有较好平衡，因此本文选择其作为主基线。

### 2.3 水面目标检测研究现状

水面目标检测相较通用数据集存在更强场景依赖性，研究通常围绕以下方向展开：  
1. 场景适配：针对反光、倒影、波浪噪声进行结构优化或数据增强。  
2. 小目标强化：通过特征金字塔增强、浅层语义补偿提升远距离目标检出。  
3. 模型轻量化：在保证精度的前提下压缩模型复杂度以适配边缘设备。  
4. 跨域泛化：提升不同天气、时段和水域条件下的稳定性。  

公开数据方面，SeaShips、MAST、SMD 等数据集为研究提供了基础支撑，但在类别平衡性、细分天气标注和边缘部署评价方面仍有不足。

### 2.4 注意力机制相关研究

注意力机制是提升复杂背景检测性能的常见手段。  
ECA 通过局部通道交互建立轻量通道注意，参数开销小，适合实时场景。  
CA 将位置信息编码进入通道建模，强化空间敏感性。  
CBAM 结合通道与空间双重注意，通常能获得更充分的特征重标定能力。  
在水面场景中，注意力机制的核心价值是抑制非目标区域响应，降低纹理噪声和反光干扰对分类与定位的负面影响。

### 2.5 多尺度融合研究

小目标检测本质上依赖高分辨率浅层特征与深层语义信息的有效耦合。  
传统 FPN/PANet 在多数通用场景下有效，但面对极端小目标或尺度跨度很大的数据时可能出现特征不匹配。  
BiFPN 类结构通过可学习融合权重提升跨尺度信息传递效率，在轻量网络中具有较高应用潜力。  
因此，本文将 BiFPN 风格融合作为后续重点验证方向之一。

### 2.6 损失函数与样本不均衡研究

目标检测中分类与定位任务的学习难度不同。正负样本比例失衡与难样本分布会显著影响训练稳定性。  
Focal Loss 通过困难样本重加权缓解类别不均衡问题。Varifocal Loss 进一步引入质量感知思想，在分类置信与定位质量协同建模方面具有优势。  
水面场景中 `buoy/person` 等小样本类别更容易受不均衡影响，因此损失函数优化具有明确研究必要性。

### 2.7 数据增强与半监督研究

数据增强是提升泛化能力的常用手段。Mosaic、MixUp 等通用增强可提升样本多样性，但水面场景通常还需要加入亮度扰动、雾雨模拟、反光干扰等专属增强策略。  
在标注成本受限的条件下，半监督方法可通过 teacher-student 伪标签流程利用无标注数据，缓解长尾类别和复杂场景样本不足问题。

### 2.8 边缘部署相关研究

水面检测任务常部署在无人艇、无人机或岸基边缘节点。部署关注点不仅是精度，还包括推理时延、显存占用、功耗和稳定性。  
ONNX 与 TensorRT 是当前常用部署路径。轻量模型与结构改进若不能在部署端保持收益，工程价值将受到限制，因此“算法性能 + 部署性能”的联合评价十分必要。

### 2.9 本文与现有工作的关系

综合上述研究现状，现有工作仍存在三类共性缺口：  
1. 多数研究只验证单一模块改进，缺少系统化消融矩阵。  
2. 对水面场景专属鲁棒性评价不充分，缺少标准化分组测试。  
3. 部署评估与训练结论常脱节，缺少可追溯闭环。  

本文的定位是：在统一训练与评估口径下，逐项完成注意力、融合、损失与鲁棒性验证，并打通部署验证链路，形成可直接复现的毕业设计工程与论文证据体系。

## 第 3 章 数据集构建与问题分析

### 3.1 数据来源与规模

当前实验口径使用 `yolo_format` 数据集：  
1. 图像总数 5490。  
2. 标注框总数 7444。  
3. 类别为 ship、boat、buoy、person、dock。  
4. 划分为 train 3842、val 1097、test 551。  

### 3.2 数据分布特点

数据分布呈长尾特征，`buoy` 与 `person` 样本相对稀缺。小目标数量偏少，且复杂光照和背景干扰样本占比不均衡。

### 3.3 任务难点

1. 倒影与反光造成背景误检。  
2. 远距离小目标易漏检。  
3. 场景域偏移导致泛化能力波动。  
4. 类别不均衡影响训练稳定性。

## 第 4 章 改进方法设计

### 4.1 基线模型

采用 YOLOv8n 作为基线，使用统一配置控制变量。

### 4.2 注意力改进

在 neck 关键层注入 ECA、CA、CBAM 三种注意力模块，形成可比较实验矩阵。

### 4.3 BiFPN 风格融合

在检测头前引入 BiFPN 风格融合适配器，提升跨尺度信息交互能力。

### 4.4 Varifocal 损失

将分类损失切换为 Varifocal，定位分支保持 YOLOv8 默认回归损失结构。

## 第 5 章 实验设计

### 5.1 实验环境

1. AutoDL + RTX 5090。  
2. Python 3.12，PyTorch 2.8，Ultralytics 8.4.36。

### 5.2 训练参数

1. `imgsz=640`，`batch=16`，`epochs=300`。  
2. `SGD`，`lr0=0.01`，`momentum=0.937`，`weight_decay=0.0005`。

### 5.3 指标与口径

1. 指标：Precision、Recall、mAP@0.5、mAP@0.5:0.95。  
2. 当前阶段采用 `experiment_summary.csv` 统一口径。  
3. 终稿将补充统一 test split 的 best.pt 复评结果。

## 第 6 章 实验结果与分析

### 6.1 注意力消融结果

| 模型 | Precision | Recall | mAP@0.5 | mAP@0.5:0.95 | time(s) |
| --- | --- | --- | --- | --- | --- |
| yolov8n_base3 | 0.93255 | 0.91347 | 0.94684 | 0.66955 | 6237.57 |
| yolov8n_eca_neck3 | 0.92555 | 0.94544 | 0.95816 | 0.67031 | 7062.55 |
| yolov8n_ca_neck | 0.91782 | 0.94119 | 0.95859 | 0.67257 | 6604.59 |
| yolov8n_cbam_neck | 0.92414 | 0.94130 | 0.95975 | 0.67269 | 6521.45 |

### 6.2 相对基线增益

1. ECA：mAP@0.5 +0.01132，Recall +0.03197，耗时 +13.23%。  
2. CA：mAP@0.5 +0.01175，mAP@0.5:0.95 +0.00302，耗时 +5.88%。  
3. CBAM：mAP@0.5 +0.01291，mAP@0.5:0.95 +0.00314，耗时 +4.55%。  

### 6.3 阶段结论

1. 三种注意力机制均优于基线。  
2. ECA 在召回上最优。  
3. CBAM 在当前口径下综合最优，适合作为后续组合实验候选。

### 6.4 风险说明

CBAM 训练出现 `adaptive_max_pool2d_backward_cuda` 非确定性警告。该警告不影响模型可用性，但需在论文中声明相关复现风险。

## 第 7 章 系统实现与部署

### 7.1 工程实现

已完成统一训练入口、实验元数据记录、自动汇总与自动对比工具链。

### 7.2 前端演示

前端已具备检测与对比页面，后续将以真实推理结果替换当前 mock 流程。

### 7.3 部署计划

已具备 ONNX/TensorRT 导出入口，后续补充真实设备速度、显存与功耗评估。

## 第 8 章 总结与展望

本文已完成注意力阶段核心闭环，验证了水面场景下注意力机制的有效性。后续将完成 Varifocal、BiFPN、鲁棒性与部署实测，形成完整论文终稿。

## 参考文献（占位，待按学校模板格式化）

[1] Redmon J, Divvala S, Girshick R, et al. You Only Look Once: Unified, Real-Time Object Detection.  
[2] Bochkovskiy A, Wang C Y, Liao H Y M. YOLOv4: Optimal Speed and Accuracy of Object Detection.  
[3] Jocher G, et al. Ultralytics YOLOv8 Documentation.  
[4] Lin T Y, Goyal P, Girshick R, et al. Focal Loss for Dense Object Detection.  
[5] Wang Q, Wu B, Zhu P, et al. ECA-Net: Efficient Channel Attention for Deep CNNs.  
[6] Hou Q, Zhou D, Feng J. Coordinate Attention for Efficient Mobile Network Design.  
[7] Woo S, Park J, Lee J Y, et al. CBAM: Convolutional Block Attention Module.  
[8] Tan M, Pang R, Le Q V. EfficientDet: Scalable and Efficient Object Detection.  
[9] Zhang H, Wang Y, Dayoub F, et al. VarifocalNet: An IoU-aware Dense Object Detector.  
[10] Bochkovskiy A, et al. CSPNet and Detection Optimization Studies.  
[11] Liu W, Anguelov D, Erhan D, et al. SSD: Single Shot MultiBox Detector.  
[12] Ren S, He K, Girshick R, et al. Faster R-CNN: Towards Real-Time Object Detection.  
[13] Zhu X, et al. Deformable DETR and End-to-End Detection Improvements.  
[14] Tarvainen A, Valpola H. Mean Teacher for Semi-Supervised Learning.  
[15] NVIDIA. TensorRT Developer Guide.

## 版本记录

1. v0.1：基线 + ECA 初稿。  
2. v0.2：补 CA + CBAM 阶段结果。  
3. v0.3：形成完整章节骨架。  
4. v0.4：扩写第 2 章相关工作与理论基础。  

