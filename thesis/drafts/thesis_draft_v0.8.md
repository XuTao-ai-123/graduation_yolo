# 基于 YOLO 的水面目标检测技术研究（论文初稿 v0.8）

作者：徐涛  
学号：222210714125  
更新时间：2026-04-14

## 摘要

水面目标检测是无人水面艇自主航行、港口智能监控与水上应急救援中的核心视觉感知任务。受强反光、倒影干扰、尺度跨度大和小目标占比高等因素影响，通用目标检测模型在水域场景中常出现误检和漏检。本文以 YOLOv8n 为基线，围绕注意力机制、多尺度特征融合与损失函数优化进行改进研究，构建可复现实验流程，并实现 ECA/CA/CBAM 注意力注入、BiFPN 风格融合、Varifocal Loss 替换及鲁棒性分组评估工具链。  
当前已完成 baseline、ECA、CA、CBAM、Varifocal、CBAM+BiFPN 六组正式实验。统一汇总口径下，CBAM 在 mAP@0.5 指标上最优（0.95975）；CBAM+BiFPN 在 mAP@0.5:0.95 上进一步提升至 0.67664，且训练时长较 CBAM 缩短约 2.66%，但 mAP@0.5 下降至 0.94901。Varifocal 在当前实现与参数设置下出现显著退化（mAP@0.5=0.45978，mAP@0.5:0.95=0.33094）。结果表明：注意力机制稳定有效，BiFPN 在高阈值综合指标上存在增益但伴随精度取舍，Varifocal 需进一步校正实现或调参后再评估。后续将继续完成鲁棒性专项与部署实测，形成论文级证据闭环。

关键词：水面目标检测；YOLOv8；注意力机制；多尺度融合；鲁棒性评估；边缘部署

## Abstract

Water-surface object detection is a critical vision task for unmanned surface vehicles, smart port surveillance, and maritime emergency response. Due to severe reflections, mirror-like backgrounds, large scale variance, and numerous small objects, generic detection models often produce false positives and missed detections in maritime scenes. This thesis uses YOLOv8n as the baseline and studies targeted improvements with attention mechanisms, multi-scale feature fusion, and loss optimization. The implemented framework includes ECA/CA/CBAM attention injection, a BiFPN-style fusion adapter, Varifocal classification loss replacement, and robustness-group evaluation tools.  
At the current stage, six official runs (baseline, ECA, CA, CBAM, Varifocal, and CBAM+BiFPN) are completed. Under a unified summary protocol, CBAM remains the best on mAP@0.5 (0.95975), while CBAM+BiFPN improves mAP@0.5:0.95 to 0.67664 and reduces training time by about 2.66% versus CBAM, with a drop in mAP@0.5 to 0.94901. In contrast, the current Varifocal setting causes severe degradation (mAP@0.5=0.45978, mAP@0.5:0.95=0.33094). These findings indicate that attention-based optimization is effective, BiFPN introduces a measurable high-threshold gain with trade-offs, and Varifocal requires further implementation checks and hyperparameter tuning before reuse in the mainline configuration. Future work will complete robustness specialization and deployment benchmarking for a full thesis-level evidence chain.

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

### 3.1 数据来源、清洗与标注规范

本研究使用项目统一数据口径 `yolo_format`，数据路径为 `/root/autodl-tmp/data/yolo_format`。  
在训练前，通过 `scripts/autodl_doctor.sh` 与数据检查脚本完成一致性质检，确保：  
1. 图像文件与标签文件一一对应。  
2. 标签行格式满足 YOLO 规范。  
3. 不存在缺失标签、孤立标签、空标签与非法标注行。  

本次质检结果显示：`missing_labels=0`、`orphan_labels=0`、`empty_labels=0`、`bad_rows=0`，说明当前实验数据满足正式训练要求。

本文采用 YOLO 标注格式，每个目标表示为：

\[
b=(x_c,y_c,w,h,c)
\]

其中 \(x_c,y_c,w,h \in [0,1]\) 为相对坐标与相对宽高，\(c\) 为类别编号。

### 3.2 数据规模与划分统计

数据总体规模如下：  
1. 图像总数：5490。  
2. 标注框总数：7444。  
3. 类别数：5（ship、boat、buoy、person、dock）。  

按训练集、验证集、测试集划分统计如下：  

| 子集 | 图像数 | 标签数 | 标注框数 | 平均每图标注框 |
| --- | ---: | ---: | ---: | ---: |
| train | 3842 | 3842 | 5282 | 1.375 |
| val | 1097 | 1097 | 1433 | 1.306 |
| test | 551 | 551 | 729 | 1.323 |
| overall | 5490 | 5490 | 7444 | 1.356 |

上述划分保证了训练、验证、测试口径统一，为后续消融与对比实验提供了可复现基础。

### 3.3 类别分布与长尾特征

按全量标注框统计，各类别分布如下：

| 类别 | 标注框数 | 占比 |
| --- | ---: | ---: |
| ship | 3517 | 47.25% |
| boat | 2497 | 33.54% |
| buoy | 92 | 1.24% |
| person | 410 | 5.51% |
| dock | 928 | 12.47% |

可以看出，数据呈明显长尾分布，高频类别（`ship`）与低频类别（`buoy`）样本量比值约为 \(3517/92 \approx 38.23\)。  
该特征会导致两类问题：  
1. 分类分支偏向高频类别，低频类别召回率易下降。  
2. 指标在小样本类别上更易波动，需结合损失函数和增强策略共同优化。

### 3.4 目标尺度分布与场景干扰

依据项目统计脚本的尺度分桶规则，标注框尺度分布为：small 602、medium 2163、large 4679。  
小目标占比约为 \(602/7444 \approx 8.09\%\)，在复杂背景下更易发生漏检。

为描述尺度差异，定义目标相对面积比：

\[
r=\frac{w\cdot h}{W\cdot H}
\]

其中 \(w,h\) 为目标框像素宽高，\(W,H\) 为图像像素宽高。  
在水面场景中，远距离目标对应较小 \(r\)，同时受反光、波纹和倒影干扰，特征表达稳定性下降。

### 3.5 任务形式化定义

设训练集为：

\[
\mathcal{D}=\{(x_i,\mathcal{Y}_i)\}_{i=1}^{N}
\]

其中 \(x_i\) 为输入图像，\(\mathcal{Y}_i=\{(b_{ij},c_{ij})\}_{j=1}^{M_i}\) 为第 \(i\) 张图像的目标集合。  
检测模型 \(f_{\theta}\) 输出候选框、类别得分与置信度，经匹配与非极大值抑制后得到最终预测集合。

本文训练目标写为：

\[
\min_{\theta}\ \mathcal{L}=
\lambda_{box}\mathcal{L}_{box}+
\lambda_{cls}\mathcal{L}_{cls}+
\lambda_{dfl}\mathcal{L}_{dfl}
\]

其中 \(\mathcal{L}_{box}\) 表示定位损失，\(\mathcal{L}_{cls}\) 表示分类损失，\(\mathcal{L}_{dfl}\) 表示分布焦点回归损失。  
后续方法改进主要作用于 \(\mathcal{L}_{cls}\) 与特征表达能力。

### 3.6 本章小结

本章完成了数据口径、分布特征与任务形式化定义。结论是：当前任务同时受到长尾分布、小目标占比和水面干扰三重影响，需要从特征增强与损失优化两条路径协同改进。

## 第 4 章 改进方法设计

### 4.1 基线网络与优化目标

本文选取 YOLOv8n 作为主基线，原因是其在参数规模、实时性和可改造性之间平衡较好，适合毕业设计中的“算法改进 + 工程部署”双目标。  
基线采用统一输入尺寸、优化器与训练轮次，确保后续消融仅反映结构改动带来的增益。

基线损失保持 YOLO 系列常用三项组合：

\[
\mathcal{L}_{base}=
\lambda_{box}\mathcal{L}_{box}+
\lambda_{cls}\mathcal{L}_{bce}+
\lambda_{dfl}\mathcal{L}_{dfl}
\]

其中 \(\mathcal{L}_{bce}\) 为默认分类损失。后续将在不改变定位分支的前提下，对分类分支与颈部特征建模进行定向增强。

### 4.2 注意力模块注入策略

注意力消融实验在 neck 的关键特征层插入模块，插入层索引统一为 `12,15,18,21`。  
控制变量原则如下：  
1. 保持训练超参数、数据划分与评估口径一致。  
2. 每次仅替换一种注意力模块。  
3. 其余结构与训练脚本保持不变。  

#### 4.2.1 ECA（Efficient Channel Attention）

ECA 采用全局平均池化获得通道描述，并通过轻量 1D 卷积建模局部通道交互：

\[
z_c=\frac{1}{HW}\sum_{i=1}^{H}\sum_{j=1}^{W}X_c(i,j)
\]

\[
a=\sigma(\text{Conv1D}_k(z)),\quad Y_c=a_c\cdot X_c
\]

其中 \(k\) 为自适应卷积核大小，\(\sigma\) 为 Sigmoid，\(a_c\) 为第 \(c\) 个通道权重。  
ECA 参数开销小，适合实时场景。

#### 4.2.2 CA（Coordinate Attention）

CA 将空间方向信息编码到通道注意力中，分别沿 \(H\) 与 \(W\) 方向聚合：

\[
z_h(c,h)=\frac{1}{W}\sum_{i=1}^{W}X_c(h,i),\quad
z_w(c,w)=\frac{1}{H}\sum_{j=1}^{H}X_c(j,w)
\]

经共享变换和分支映射得到方向注意力 \(a_h,a_w\)，最终输出为：

\[
Y_c(i,j)=X_c(i,j)\cdot a_h(c,i)\cdot a_w(c,j)
\]

该机制兼顾通道选择与位置信息，对细粒度目标定位更友好。

#### 4.2.3 CBAM（Convolutional Block Attention Module）

CBAM 采用“通道注意力 + 空间注意力”串联结构。  
通道注意力：

\[
M_c(F)=\sigma(\text{MLP}(\text{AvgPool}(F))+\text{MLP}(\text{MaxPool}(F)))
\]

\[
F'=M_c(F)\odot F
\]

空间注意力：

\[
M_s(F')=\sigma(f^{7\times7}([\text{AvgPool}(F');\text{MaxPool}(F')]))
\]

\[
F''=M_s(F')\odot F'
\]

其中 \(\odot\) 表示逐元素乘法。CBAM 对复杂背景抑制更充分，但计算开销略高于 ECA。

### 4.3 BiFPN 风格融合适配器

为提升多尺度信息交互效率，本文在检测头前引入 BiFPN 风格加权融合。  
对输入特征 \(\{F_i\}\) 定义可学习权重 \(w_i\)，先约束为非负并归一化：

\[
\tilde{w}_i=\text{ReLU}(w_i),\quad
\alpha_i=\frac{\tilde{w}_i}{\varepsilon+\sum_j \tilde{w}_j}
\]

\[
F_{out}=\sum_i \alpha_i\cdot \text{Resize}(F_i)
\]

其中 \(\varepsilon\) 为数值稳定项。  
该结构通过学习不同尺度贡献权重，缓解固定加和带来的信息不匹配问题，理论上更利于远距离小目标检测。

### 4.4 Varifocal 分类损失

针对长尾分布和样本质量差异，本文在分类分支引入 Varifocal Loss（VFL），以 IoU 感知目标分数替代硬标签。  
设 \(p\in(0,1)\) 为预测分类分数，\(q\in[0,1]\) 为质量标签（正样本由 IoU 映射，负样本为 0），VFL 可写为：

\[
\mathcal{L}_{vfl}(p,q)=
-q\big(q\log p+(1-q)\log(1-p)\big)
-\alpha(1-q)p^{\gamma}\log(1-p)
\]

其中 \(\alpha,\gamma\) 为调节系数。  
与 BCE 相比，VFL 对高质量正样本赋予更强监督，同时抑制大量低质量负样本对训练的干扰。

### 4.5 消融矩阵与可复现控制

本文采用分阶段消融矩阵：  
1. Baseline：`yolov8n_base3`。  
2. 注意力分支：`yolov8n_eca_neck3`、`yolov8n_ca_neck`、`yolov8n_cbam_neck`。  
3. 融合与损失分支：BiFPN、Varifocal 单独与组合实验。  

可复现控制措施包括：  
1. 固定数据划分、输入尺寸与训练超参数。  
2. 固定脚本入口并自动记录 `experiment_meta.yaml`。  
3. 统一由 `summarize_runs.py` 生成汇总结果，避免人工抄录误差。  

### 4.6 复杂度与部署可行性分析

在已完成注意力实验中，模型复杂度保持在同一量级：  
1. ECA 方案约 3.01M 参数、8.1 GFLOPs。  
2. CA 方案约 3.02M 参数、8.1 GFLOPs。  
3. CBAM 方案约 3.02M 参数、8.1 GFLOPs。  

说明当前改造主要提升特征表达质量，而未显著破坏轻量化特性。该结果为后续 ONNX/TensorRT 部署验证提供了可行性基础。

### 4.7 本章小结

本章给出了从基线到改进模块的完整技术路径：以注意力增强特征选择能力，以 BiFPN 提升跨尺度融合效率，以 Varifocal 优化分类监督质量，并通过统一消融矩阵保证结论可比较、可复现。

## 第 5 章 实验设计

### 5.1 实验平台与软件环境

本研究在 AutoDL 云端 GPU 平台完成训练与评估，核心环境配置如下：  
1. 硬件：NVIDIA GeForce RTX 5090（约 32GB 显存）。  
2. 软件：Python 3.12、PyTorch 2.8.0+cu128、Ultralytics 8.4.36。  
3. 工程目录：`/root/autodl-tmp/graduation_yolo`。  
4. 数据目录：`/root/autodl-tmp/data/yolo_format`。  

为保证实验可复现，所有正式训练均通过统一脚本入口执行，并在 run 目录保存 `args.yaml`、`results.csv`、`experiment_meta.yaml` 与 `best.pt`。

### 5.2 数据集设置与划分

本文当前实验使用 `yolo_format` 数据口径，数据统计如下：  
1. 图像总数：5490。  
2. 标注框总数：7444。  
3. 类别：ship、boat、buoy、person、dock。  
4. 划分：train 3842、val 1097、test 551。  

上述划分与开题方案中的训练流程一致，可支撑基线训练、消融实验、对比实验与鲁棒性分组评估。

图表占位建议：  
1. 图 5-1 数据集来源与处理流程图（原始数据 -> 清洗 -> YOLO 格式 -> 划分）。  
2. 表 5-1 数据集统计表（图像数、框数、类别分布）。  

### 5.3 训练参数与控制变量

正式实验采用统一基础参数：  
1. 输入尺寸：`imgsz=640`。  
2. batch size：`batch=16`。  
3. 训练轮数：`epochs=300`（含 early stopping）。  
4. 优化器：`SGD`。  
5. 学习率与动量：`lr0=0.01`，`momentum=0.937`。  
6. 权重衰减：`weight_decay=0.0005`。  

控制变量原则：  
1. 注意力消融阶段仅改变注意力模块类型（ECA/CA/CBAM），其余参数保持一致。  
2. 损失函数实验仅替换分类损失（BCE/Varifocal），回归损失保持 YOLOv8 默认设置。  
3. 多尺度融合实验仅引入 `bifpn_detect` 融合结构，保持其他配置不变。  

图表占位建议：  
1. 表 5-2 控制变量设计表（实验组、变更项、固定项、说明）。  

### 5.4 评估指标与统计口径

本文采用以下指标评估模型性能：  
1. Precision。  
2. Recall。  
3. mAP@0.5。  
4. mAP@0.5:0.95。  
5. 训练时长（time seconds，作为工程效率参考）。

当前阶段的汇总结果来自 `experiment_summary.csv`（由各 run 的 `results.csv` 自动汇总）。  
为保证终稿严谨性，后续将补充“统一 test split + best.pt 复评”主表，作为最终论文口径。

图表占位建议：  
1. 表 5-3 评价指标定义表（指标含义、计算方式、用途）。  

### 5.5 实验流程与产物管理

实验执行流程如下：  
1. 运行 `autodl_doctor.sh` 进行环境与数据体检。  
2. 运行分阶段训练脚本（stage1/stage2/stage3/stage_compare）。  
3. 运行 `summarize_runs.py` 生成实验汇总表。  
4. 运行 `compare_runs.py` 生成成对对比报告。  
5. 关键 run 与对比文档打包存档至 `autodl-fs`。  

图表占位建议：  
1. 图 5-2 实验执行流程图（训练 -> 汇总 -> 对比 -> 存档）。  
2. 表 5-4 主要实验任务与对应脚本表。  

## 第 6 章 实验结果与分析

### 6.1 注意力消融结果

| 模型 | Precision | Recall | mAP@0.5 | mAP@0.5:0.95 | time(s) |
| --- | --- | --- | --- | --- | --- |
| yolov8n_base3 | 0.93255 | 0.91347 | 0.94684 | 0.66955 | 6237.57 |
| yolov8n_eca_neck3 | 0.92555 | 0.94544 | 0.95816 | 0.67031 | 7062.55 |
| yolov8n_ca_neck | 0.91782 | 0.94119 | 0.95859 | 0.67257 | 6604.59 |
| yolov8n_cbam_neck | 0.92414 | 0.94130 | 0.95975 | 0.67269 | 6521.45 |

### 6.2 Varifocal 损失消融结果

为评估损失函数替换效果，本文将 `yolov8n_varifocal3` 与 `yolov8n_base3`、`yolov8n_cbam_neck` 进行同口径对比：

| 模型 | cls_loss | Precision | Recall | mAP@0.5 | mAP@0.5:0.95 | time(s) |
| --- | --- | --- | --- | --- | --- | --- |
| yolov8n_base3 | bce | 0.93255 | 0.91347 | 0.94684 | 0.66955 | 6237.57 |
| yolov8n_cbam_neck | bce | 0.92414 | 0.94130 | 0.95975 | 0.67269 | 6521.45 |
| yolov8n_varifocal3 | varifocal | 0.57191 | 0.50333 | 0.45978 | 0.33094 | 6470.35 |

相对变化如下：  
1. `Varifocal vs Base3`：`Precision -0.36064`，`Recall -0.41014`，`mAP@0.5 -0.48706`，`mAP@0.5:0.95 -0.33861`，耗时 `+3.73%`。  
2. `Varifocal vs CBAM`：`Precision -0.35223`，`Recall -0.43797`，`mAP@0.5 -0.49997`，`mAP@0.5:0.95 -0.34175`。  

结论是：在当前实现与超参数（`vfl_gamma=2.0`、`vfl_alpha=0.75`）下，Varifocal 显著退化，不满足主线方案采用条件。

### 6.3 Varifocal 类别级表现（best.pt 验证日志）

`yolov8n_varifocal3` 的类别级结果如下：

| 类别 | Precision | Recall | mAP@0.5 | mAP@0.5:0.95 |
| --- | ---: | ---: | ---: | ---: |
| ship | 0.539 | 0.796 | 0.639 | 0.522 |
| boat | 0.427 | 0.592 | 0.519 | 0.364 |
| buoy | 1.000 | 0.000 | 0.215 | 0.0922 |
| person | 0.238 | 0.465 | 0.234 | 0.163 |
| dock | 0.652 | 0.672 | 0.683 | 0.514 |

从类别层面看，低频类（`buoy`、`person`）退化最明显，说明当前配置下损失重加权未缓解长尾，反而加剧了有效正样本学习不足的问题。

### 6.4 失效现象与原因分析

结合训练日志与汇总表，观察到以下异常信号：  
1. `train_cls_loss` 约为 `7e-05`，而 `val_cls_loss` 约为 `2.17457`，训练与验证分类损失尺度差异过大。  
2. 总体 `Precision/Recall/mAP` 同时大幅下降，说明不是“阈值取舍”问题，而是分类学习本身失稳。  
3. 当前 VFL 参数可能与本任务样本分布不匹配，尤其在小样本类别上抑制过强。  
4. 质量标签构造、样本分配策略与 VFL 的耦合方式仍需复核。  

因此，本阶段将 Varifocal 结论定义为“负结果成立，需后续修正后再复验”。

### 6.5 BiFPN 组合实验结果（CBAM + BiFPN）

在注意力主线基础上，进一步评估 `yolov8n_cbam_neck_bifpn`：

| 模型 | Precision | Recall | mAP@0.5 | mAP@0.5:0.95 | time(s) |
| --- | ---: | ---: | ---: | ---: | ---: |
| yolov8n_base3 | 0.93255 | 0.91347 | 0.94684 | 0.66955 | 6237.57 |
| yolov8n_cbam_neck | 0.92414 | 0.94130 | 0.95975 | 0.67269 | 6521.45 |
| yolov8n_cbam_neck_bifpn | 0.90333 | 0.93733 | 0.94901 | 0.67664 | 6347.95 |

相对变化如下：  
1. `CBAM+BiFPN vs Base3`：`Precision -0.02922`，`Recall +0.02386`，`mAP@0.5 +0.00217`，`mAP@0.5:0.95 +0.00709`，耗时 `+1.77%`。  
2. `CBAM+BiFPN vs CBAM`：`Precision -0.02081`，`Recall -0.00397`，`mAP@0.5 -0.01074`，`mAP@0.5:0.95 +0.00395`，耗时 `-2.66%`。  

结论：BiFPN 在高阈值综合指标（mAP@0.5:0.95）上有提升，并降低了训练时长，但牺牲了 mAP@0.5 与 Precision。

### 6.6 阶段综合结论与主线调整

1. 注意力模块（ECA/CA/CBAM）在本数据集上均有效，CBAM 仍是 mAP@0.5 最优方案。  
2. CBAM+BiFPN 在 mAP@0.5:0.95 上优于 CBAM（+0.00395），说明多尺度融合对高阈值定位质量有帮助。  
3. Varifocal 当前版本显著退化，不进入主线最佳模型。  
4. 当前主线策略调整为“双候选并行”：`CBAM`（精度优先）与 `CBAM+BiFPN`（高阈值与效率平衡），后续用统一 test split 与鲁棒性结果最终定版。  

### 6.7 风险与有效性威胁

1. 评估口径：当前主要基于 `experiment_summary.csv`，终稿仍需补统一 `test split + best.pt` 主表。  
2. 长尾影响：`buoy/person` 样本稀缺导致指标方差较大，结论需结合类别置信区间讨论。  
3. 确定性：CBAM/CBAM+BiFPN 训练存在 `adaptive_max_pool2d_backward_cuda` 非确定性警告，需在论文中说明复现边界。  
4. 实现耦合：Varifocal 退化可能来自实现细节与参数共同作用，尚不能直接推断“VFL 理论无效”。  

### 6.8 下一轮实验计划（基于当前结果）

1. 对 `CBAM` 与 `CBAM+BiFPN` 进行统一 test split 复评，形成终稿主表。  
2. 启动鲁棒性分组评估（光照、天气、小目标分桶）比较两者泛化差异。  
3. 若 `CBAM+BiFPN` 在鲁棒性与部署时延上占优，则作为终版候选；否则保留 `CBAM` 为终版。  
4. 保持所有 run 的 `experiment_meta.yaml` 与 compare 报告归档，保证可追溯。  

## 第 7 章 系统实现与部署

### 7.1 工程实现架构

本项目采用“训练脚手架 + 实验工具链 + 前端展示”的工程结构：  
1. `src/`：训练、评估、导出与模块注入核心代码。  
2. `scripts/`：阶段化训练、数据处理、鲁棒性评估、实验汇总与对比脚本。  
3. `docs/`：实验流程、进度审计、存档记录与论文草稿。  
4. `frontend/`：答辩演示前端页面。  

通过统一入口脚本，能够保证不同阶段实验的执行方式一致，减少人工命令差异导致的口径偏移。

### 7.2 训练与评估工具链

当前已完成的关键能力如下：  
1. 统一训练入口（支持注意力、融合、损失函数切换）。  
2. 自动写入实验元数据（`experiment_meta.yaml`）。  
3. 自动汇总 run 指标（`experiment_summary.csv`）。  
4. 自动生成对比报告（`compare_*.md`）。  
5. 鲁棒性分组与评估脚本（自动分组 + 人工标签扩展）。  

这套工具链可直接支撑论文中“实验可追溯、可复现、可对比”的要求。

图表占位建议：  
1. 图 7-1 系统代码结构图。  
2. 图 7-2 实验工具链调用关系图。  
3. 表 7-1 工具链产物映射表（脚本、输入、输出、用途）。  

### 7.3 前端演示系统现状

前端已构建首页、检测页、历史页、模型对比页、鲁棒性页与系统说明页，具备完整演示流程。  
当前状态以演示为主，检测部分仍有 mock 流程。后续需完成两项联动：  
1. 用真实推理接口替换 `runMockDetection()`。  
2. 用实验产物（csv/json）替换页面静态指标常量。  

完成上述改造后，可形成“训练结果 -> 前端展示 -> 答辩演示”的闭环。

### 7.4 模型导出与部署路径

当前已具备 ONNX/TensorRT 导出入口，部署路径规划如下：  
1. 导出最佳模型权重为 ONNX。  
2. 在目标设备侧进行 TensorRT FP16 推理验证。  
3. 记录延迟、吞吐、显存占用与功耗指标。  
4. 对比不同模型在部署端的精度-速度权衡。  

图表占位建议：  
1. 图 7-3 部署验证流程图（模型导出 -> 引擎构建 -> 推理评测 -> 指标回写）。  
2. 表 7-2 导出格式与部署步骤表。  
3. 表 7-3 部署评测指标定义与记录模板。  

### 7.5 本章小结

本章明确了项目从代码实现到部署验证的工程路径。现阶段训练与评估工具链已基本完备，下一步重点是前端真实联动与部署实测数据补齐。

## 第 8 章 总结与展望

本文已完成注意力、损失函数与 BiFPN 组合三个关键阶段的实证验证：注意力机制在本任务上稳定有效，Varifocal 当前配置显著退化；CBAM+BiFPN 在 mAP@0.5:0.95 上高于 CBAM，但在 mAP@0.5 与 Precision 上存在回落。该结果为论文提供了“增益与边界并存”的完整证据链。后续将通过统一 test split、鲁棒性专项与部署时延测试，在 `CBAM` 与 `CBAM+BiFPN` 两个候选间完成终版定型。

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
5. v0.5：扩写第 6 章结果分析并新增答辩讲述模板。  
6. v0.6：重写第 5 章实验设计与第 7 章系统实现，补充终稿口吻与图表占位说明。  
7. v0.7：补充 Varifocal 正式结果，更新第 6 章为“注意力有效 + Varifocal 负结果”的阶段结论。  
8. v0.8：补充 CBAM+BiFPN 正式结果，更新阶段结论为“CBAM mAP50最优、CBAM+BiFPN mAP50-95更优”的双候选主线。  
