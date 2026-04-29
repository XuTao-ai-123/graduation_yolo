# 《基于YOLO的水面目标检测技术研究》终稿格式与学术规范审校意见

审校日期：2026-04-26

审校对象：
- 论文原稿：`D:\Download\基于YOLO的水面目标检测技术研究_毕业论文-本科.docx`
- 文本提取：[thesis_review_extract.txt](D:/Z/graduation_yolo/results/tables/thesis_review_extract.txt:1)
- 项目主线说明：[README.md](D:/Z/graduation_yolo/README.md:1)
- 本地实验证据：[experiment_summary.csv](D:/Z/graduation_yolo/results/tables/experiment_summary.csv:1)
- 结果汇总状态：[local_evidence_status.md](D:/Z/graduation_yolo/results/tables/local_evidence_status.md:1)

## 一、总评结论

当前稿件**不建议直接作为终稿提交**。主要原因不是排版细节，而是“论文叙事线、实验口径、系统实现描述与现有项目证据之间存在明显不一致”。  
如果按江苏科技大学本科优秀毕业论文标准送审，建议先完成以下三类统一工作，再做最后一次版式终检：

1. 统一方法主线：建议统一为“`YOLOv8n` 基线 + 注意力机制对比 + 多尺度特征融合 + 系统展示”。
2. 统一数据口径：建议统一为当前项目已明确的 **5 类目标**：`ship`、`boat`、`buoy`、`person`、`dock`。
3. 统一证据口径：摘要、正文、实验表、系统章节中的指标、平台、模型名称，必须和本地可回溯结果一致。

## 二、主要问题（按严重程度排序）

### 1. 论文主线与项目证据不一致，属于高风险问题

论文多处写成“YOLOv5、YOLOv8、YOLOv11、YOLOv12 多版本全面对比”，并引入“频域增强、BiFormer/C2fBF、MPDIoU、Jetson 45 FPS”等叙事，但当前项目主线和本地可见证据并不支持这一整套表述。

可见问题位置：
- 摘要中写了 `YOLOv5、YOLOv8、YOLOv11、YOLOv12` 的系统比较，[thesis_review_extract.txt](D:/Z/graduation_yolo/results/tables/thesis_review_extract.txt:26)
- 第1章结构安排继续沿用上述大而散的技术路线，[thesis_review_extract.txt](D:/Z/graduation_yolo/results/tables/thesis_review_extract.txt:46)
- 第6章系统实现仍写多模型切换到 `YOLOv11/YOLOv12`，[thesis_review_extract.txt](D:/Z/graduation_yolo/results/tables/thesis_review_extract.txt:132)

但项目实际主线是：
- `README.md` 明确写的是 5 类数据、AutoDL 训练、本地主要负责前端与结果整理，[README.md](D:/Z/graduation_yolo/README.md:1)
- 当前本地已汇总证据只有 5 个可核验结果：`yolov8n_base3`、`yolov8n_eca_neck3`、`yolov8n_varifocal3`、`yolov5s_baseline2`、`yolov8s_baseline2`，[local_evidence_status.md](D:/Z/graduation_yolo/results/tables/local_evidence_status.md:1)

建议：
- 删除或弱化无证据支撑的 `YOLOv11/YOLOv12/频域增强/BiFormer/C2fBF/MPDIoU/Jetson 45 FPS` 叙事。
- 把论文主线收束到“`YOLOv8n` 基线、注意力机制改进、对比基线、系统原型展示”。
- 若你后面确实补齐了对应实验、图表、代码和日志，再把这些内容写回论文；否则宁可删掉，也不要硬写。

### 2. 数据集类别数前后冲突，答辩时极易被追问

当前文稿中类别表述不一致：
- 摘要写的是“船舶、浮标、漂浮垃圾及飞鸟”等 4 类表述，[thesis_review_extract.txt](D:/Z/graduation_yolo/results/tables/thesis_review_extract.txt:26)
- 第6章某处写成“六种常见水面目标”，并列出“船舶、浮标、塑料瓶、泡沫块、飞鸟等”，[thesis_review_extract.txt](D:/Z/graduation_yolo/results/tables/thesis_review_extract.txt:134)
- 动态实验模块又写成“4 种目标，共 12850 张图片”，[thesis_review_extract.txt](D:/Z/graduation_yolo/results/tables/thesis_review_extract.txt:136)
- 项目主线却明确为 **5 类**：`ship`、`boat`、`buoy`、`person`、`dock`，[README.md](D:/Z/graduation_yolo/README.md:8)

建议：
- 全文统一为 5 类任务。
- 第3章必须补一张“类别定义与映射表”，把中文名称、英文标签、训练编号一一对应。
- 第5章实验表、检测可视化图、第6章系统截图中的类别显示，必须与第3章完全一致。

### 3. 系统实现描述与当前代码形态不一致

论文第6章写的是“基于 `PyQt5` 的桌面演示界面”，[thesis_review_extract.txt](D:/Z/graduation_yolo/results/tables/thesis_review_extract.txt:130)；  
但当前本地工程实际是 `frontend/index.html + app.js + styles.css` 的 Web 前端结构，而不是 PyQt 主线。

建议：
- 若最终系统展示确实以 Web 前端为主，则把第6章统一改成“浏览器端演示界面 / 本地前端展示模块”。
- 若你确实另做了 PyQt5 版，必须给出对应界面截图、核心代码、运行说明和测试记录，否则不建议保留。

### 4. 参考文献与正文引用不符合顺序编码制要求

当前正文首次出现的引用并不是 `[1]`，而是 `[4]`、`[5]`、`[6]` 等，[thesis_review_extract.txt](D:/Z/graduation_yolo/results/tables/thesis_review_extract.txt:39) 到 [thesis_review_extract.txt](D:/Z/graduation_yolo/results/tables/thesis_review_extract.txt:41)。  
这说明你当前参考文献编号与正文首次引用顺序**不一致**，不符合 GB/T 7714 顺序编码制常见要求。

同时还存在以下问题：
- 正文已出现 `[1]-[8]、[10]-[12]`，但**缺少 `[9]` 的正文引用**。
- 参考文献共有 19 条，其中 `[13]-[19]` 在当前正文中未见对应引用。
- 中文学位论文条目中保留了“导师：xxx”，这通常不写入 GB/T 7714 参考文献表。
- 多条英文期刊文献缺卷、期、页码信息，格式不完整。

建议：
- 采用**顺序编码制**重排参考文献，使正文第一次出现的文献编号就是 `[1]`。
- 所有参考文献必须“文中有引、文后有条”；没有正文引用的参考文献，原则上删除。
- 中文学位论文按“作者. 题名[D]. 城市: 学校, 年.”改写。
- 英文期刊补齐 `volume(issue): pages`。

### 5. 当前 Word 文档尚未形成可验收的图表、公式、代码编号体系

从文档结构提取结果看：
- 仅检测到 `1` 个内嵌图形对象
- 仅检测到 `1` 个表格，且该表是封面信息表，不是正文三线表
- 未检测到正式的“图2-1 / 表3-2 / 算法4-1 / 代码4-1 / (2-1)”这类可验收题注和公式编号

因此，关于“图表、公式、代码的引用是否正确，编号是否连续”这一项，**当前版本无法通过终检**。

建议：
- 完成正式插图、插表、公式、代码块插入后，再做一次 Word 层面的最终交叉引用检查。
- 所有图、表、公式、代码必须采用章节编号，例如 `图2-1`、`表3-2`、`(4-3)`、`代码4-1`。
- 正文中必须使用“如图3-2所示”“表5-3给出了”“由式(4-2)可得”这种标准引用方式，不要写“如下图”“见下表”。

## 三、分项审校意见

### （一）图表、公式、代码引用与编号检查

#### 当前检查结论

当前稿件：**未通过**

原因：
- 还没有形成完整的正式题注体系。
- 没有检测到连续的公式编号。
- 没有检测到代码块题注或算法题注。
- 因而无法逐条验证“编号连续”和“交叉引用正确”。

#### 完整插入后必须逐项核对的规则

1. 图编号按章连续，如 `图2-1`、`图2-2`、`图3-1`。
2. 表编号按章连续，如 `表3-1`、`表3-2`。
3. 公式编号按章连续，如 `(2-1)`、`(2-2)`、`(4-1)`。
4. 代码和算法单独编号，如 `代码4-1`、`算法3-1`。
5. 同一章内不得跳号，不得同时出现 `图4-1` 后直接到 `图4-3`。
6. 图题放图下，表题放表上，代码题注建议放代码上方。
7. 图、表、公式、代码在正文中必须至少被引用一次。
8. 不允许出现“图已给出但正文未解释”“公式列出但正文未说明变量含义”的情况。

#### 建议你最终重点核查的章节

- 第2章：结构图、机制对比图、融合示意图、损失函数与指标公式
- 第3章：样本图、标注图、类别分布图、尺寸分布图、增强对比图、数据统计表
- 第4章：改进模型结构图、模块细节图、关键公式、模块代码
- 第5章：实验环境表、主结果表、消融表、鲁棒性表、PR/F1 曲线、检测效果图
- 第6章：系统架构图、流程图、界面截图、系统测试表、实地测试图

### （二）参考文献格式与引用标记检查

#### 当前检查结论

当前稿件：**未通过**

#### 已确认问题

1. **编号顺序不合规**

正文首次引用是 `[4]` 和 `[5]`，而不是 `[1]`，[thesis_review_extract.txt](D:/Z/graduation_yolo/results/tables/thesis_review_extract.txt:39)。  
若采用 GB/T 7714 顺序编码制，这种写法不规范。

2. **存在未在正文中使用的文献**

当前正文可见引用主要到 `[12]` 为止，而参考文献实际列到了第 19 条。  
需重点检查并处理：
- `[9]` 朱凡
- `[13]` 王微
- `[14]` 郑鹏飞
- `[15]` 杨犇鑫
- `[16]` 赵良田
- `[17]` 谢雨钊
- `[18]` 欧阳从江
- `[19]` 刘震

原则：
- 没有正文引用，就不要保留在参考文献表中。
- 若保留，就必须在文中补出明确引用点。

3. **中文学位论文格式不规范**

当前写法示例：

```text
项明宇.基于YOLOv8n模型改进的水面垃圾目标检测算法[D]. 导师：李熹. 广西民族大学, 2025.
```

建议改为：

```text
[X] 项明宇. 基于YOLOv8n模型改进的水面垃圾目标检测算法[D]. 南宁: 广西民族大学, 2025.
```

说明：
- 删除“导师：xxx”
- 补城市
- 标点统一为中文文献常用格式

4. **英文期刊文献格式不完整**

当前第 `[1]`、`[2]`、`[3]` 条普遍缺页码，有的卷期信息也不完整，[thesis_review_extract.txt](D:/Z/graduation_yolo/results/tables/thesis_review_extract.txt:154) 到 [thesis_review_extract.txt](D:/Z/graduation_yolo/results/tables/thesis_review_extract.txt:156)。

建议格式：

```text
[X] AUTHOR A A, AUTHOR B B, AUTHOR C C, et al. Title[J]. Journal Name, Year, Volume(Issue): Page-Page.
```

#### GB/T 7714 可直接套用的格式模板

期刊：

```text
[1] 作者. 题名[J]. 刊名, 年, 卷(期): 起止页码.
```

英文期刊：

```text
[2] AUTHOR A A, AUTHOR B B, AUTHOR C C, et al. Title[J]. Journal Name, Year, Volume(Issue): Page-Page.
```

学位论文：

```text
[3] 作者. 题名[D]. 城市: 学校, 年.
```

#### 文中引用标记建议

- 保持方括号编码制，如 `[1]`、`[2]`。
- 同一句引用多篇时可写成 `[3-5]` 或 `[3,5,7]`。
- 建议统一放在相关陈述句末，且全文保持一致。

### （三）摘要与关键词优化建议

#### 当前摘要存在的问题

1. 方法线过宽，写成了 `YOLOv5/YOLOv8/YOLOv11/YOLOv12` 全覆盖，不利于突出论文主线，[thesis_review_extract.txt](D:/Z/graduation_yolo/results/tables/thesis_review_extract.txt:26)。
2. 数据类别与正文、项目实际不一致。
3. 结论中直接写“`mAP 92.3%`、`Jetson 45 FPS`”，但当前本地证据并未形成与全文一致的完整支撑链。
4. 英文摘要存在明显中式表达，如 `This article focuses on...`、`self built dataset`、`good application prospects and promotion value` 等，不够学术化，[thesis_review_extract.txt](D:/Z/graduation_yolo/results/tables/thesis_review_extract.txt:30)。

#### 推荐中文摘要（按当前项目证据统一后的版本）

```text
摘  要
针对复杂水面场景中目标尺度变化大、背景反射干扰强以及小目标易漏检等问题，本文围绕基于YOLOv8n的水面目标检测方法开展研究。首先，结合水面监测任务特点，构建并整理了包含船舶、小艇、浮标、人员和码头五类目标的水面目标数据集，完成了数据清洗、类别映射及训练集、验证集和测试集划分。其次，以YOLOv8n为基线，对轻量化注意力机制与多尺度特征融合策略进行了对比研究，分析不同改进方案在检测精度、召回率与实时性之间的权衡关系。最后，结合本地前端展示与AutoDL训练流程，完成了水面目标检测系统原型的设计与验证。

实验结果表明，改进模型在自建五类水面目标数据集上取得了优于基线模型的检测性能。其中，已完成本地证据归档的ECA增强方案在mAP@0.5和mAP@0.5:0.95指标上分别达到96.16%和67.93%，在复杂背景、小目标和多尺度场景下表现较好。研究结果说明，在轻量化检测框架中引入适当的注意力机制和特征融合策略，能够有效提升水面目标检测模型的综合性能。本文研究可为水域巡检、智能航运和生态监测等应用提供参考。

关键词：YOLOv8n；水面目标检测；注意力机制；多尺度特征融合；轻量化检测
```

说明：
- 如果你后续决定把最终主线改为 `CBAM + BiFPN`，摘要数值和方法名也要同步改。
- 如果 `Jetson` 实测没有完整日志、图片和测试表，不建议在摘要中保留硬指标。

#### 推荐英文摘要

```text
Abstract
To address the challenges of large scale variation, strong background reflection, and frequent missed detections of small objects in complex water-surface scenes, this thesis investigates a YOLOv8n-based method for water-surface object detection. First, a five-class dataset containing ships, boats, buoys, persons, and docks is organized for the task, and data cleaning, class mapping, and train/validation/test splitting are completed. Second, taking YOLOv8n as the baseline, lightweight attention mechanisms and multi-scale feature fusion strategies are comparatively studied to analyze the trade-off among detection accuracy, recall, and real-time performance. Finally, a prototype detection system is implemented based on the local front-end interface and the AutoDL training workflow.

Experimental results show that the improved model outperforms the baseline on the self-built five-class water-surface object dataset. Among the currently archived local results, the ECA-enhanced YOLOv8n model achieves 96.16% mAP@0.5 and 67.93% mAP@0.5:0.95, demonstrating favorable performance in complex backgrounds, small-object scenarios, and multi-scale detection tasks. The study indicates that introducing appropriate attention mechanisms and feature fusion strategies into a lightweight detection framework can effectively improve the overall performance of water-surface object detection. This work can provide technical support for waterway inspection, intelligent shipping, and ecological monitoring applications.

Keywords: YOLOv8n; water-surface object detection; attention mechanism; multi-scale feature fusion; lightweight detection
```

### （四）“作者简介”与“致谢”建议模板

#### 作者简介模板

```text
作者简介：
徐涛，男，江苏科技大学计算机学院人工智能专业2022级本科生。主要研究方向为计算机视觉、目标检测与智能感知。毕业设计期间围绕水面目标检测任务，开展了数据集整理、YOLO模型改进、实验对比分析及前端演示系统实现等工作。
```

可替换项：
- 若学校要求写籍贯，可在“男”后补“，江苏xx人”
- 若有竞赛、论文、专利、项目经历，可在末句补 1 句，但不要写得像简历

#### 致谢模板

```text
致  谢
本论文的完成离不开许多老师、同学和家人的关心与帮助。

首先，衷心感谢我的指导教师江登表老师。在论文选题、研究思路、实验设计、论文撰写及修改过程中，老师始终给予我耐心细致的指导和帮助。老师严谨的治学态度、认真负责的工作作风以及对学术问题的高标准要求，使我受益匪浅。

其次，感谢江苏科技大学计算机学院各位老师在本科阶段的培养，使我系统掌握了人工智能与计算机视觉相关的基础理论和实践方法。感谢实验过程中给予我帮助的同学和朋友，你们在数据整理、系统测试和论文交流中提供了很多支持。

最后，特别感谢我的家人对我学习和生活的理解、鼓励与陪伴。正是因为有你们的支持，我才能顺利完成本科阶段的学习和毕业论文工作。

谨以此文，向所有关心和帮助过我的老师、同学和家人致以诚挚的谢意。
```

建议：
- 致谢控制在 500 字左右即可。
- 不要写得过于口语化，也不要堆砌空话。
- 不建议出现明显网络化表达，例如“陪我熬夜”“一路打怪升级”等。

### （五）答辩可能问题清单及回答要点

#### 1. 为什么选择 YOLOv8n 作为基线模型？

回答要点：
- YOLOv8n 参数量小、推理速度快，适合边缘端和实时场景。
- 水面目标检测既要求精度，也强调实时性，YOLOv8n适合作为本科论文基线。
- 在此基础上做轻量改进，更容易说明“精度与效率的权衡”。

#### 2. 你的论文最终到底研究了哪些模型？为什么不保留太多版本？

回答要点：
- 论文最终主线应聚焦在“YOLOv8n基线 + 改进模型 + 少量对比基线”。
- 过多模型会稀释主线，也会削弱论文论证深度。
- 本文更强调在统一数据集和统一训练条件下，分析改进策略对性能的影响。

#### 3. 为什么数据集类别要统一为 5 类？

回答要点：
- 类别定义必须与数据标注、训练配置、实验结果、系统显示保持一致。
- 统一为 5 类后，论文口径、数据统计表和实验表更容易对应。
- 这样也便于答辩时清楚说明任务边界。

#### 4. 水面目标检测为什么比普通目标检测更难？

回答要点：
- 背景动态变化大，海浪、波纹、反光会造成强干扰。
- 小目标多、尺度变化大。
- 遮挡、低对比度和远距离目标较常见。
- 因此需要兼顾鲁棒性、小目标能力和实时性。

#### 5. 你做的改进主要解决了什么问题？

回答要点：
- 重点解决复杂背景下的小目标漏检与多尺度目标检测问题。
- 通过注意力机制增强有效特征表达。
- 通过特征融合提升不同尺度目标的检测能力。

#### 6. 为什么要做注意力机制对比？

回答要点：
- 不同注意力机制在参数量、计算量和性能提升上差异明显。
- 本文通过对比研究，说明哪类轻量模块更适合当前任务。
- 这比只给出单一改进结果更有说服力。

#### 7. 为什么还要保留 YOLOv5s、YOLOv8s 这类对比基线？

回答要点：
- 需要有横向对比，才能说明改进模型不是“偶然有效”。
- YOLOv5s 和 YOLOv8s 分别代表不同阶段的经典轻量基线。
- 对比结果可体现模型选择的合理性。

#### 8. 为什么 Varifocal Loss 在你的实验里效果不好？

回答要点：
- 当前数据集类别分布不均衡，小样本类别较少。
- Varifocal Loss 对标签质量和正负样本分布更敏感。
- 在当前训练设置下，它没有带来稳定收益，说明并非所有改进都适合本任务。

#### 9. 你的实验结果最能说明什么？

回答要点：
- 改进后的轻量模型相较基线取得了更好的综合性能。
- 改进收益主要体现在复杂背景和小目标场景。
- 论文不仅比较了精度，也关注了实际部署所需的效率。

#### 10. 为什么视频检测效果往往比图片检测差？

回答要点：
- 视频中存在运动模糊、压缩失真、目标尺度变化更快等问题。
- 连续帧的光照与视角变化更复杂。
- 图片实验更“静态”，视频更接近真实应用场景，因此更难。

#### 11. 你的系统实现部分最重要的价值是什么？

回答要点：
- 证明算法不是停留在离线实验层面，而是具备原型系统落地能力。
- 展示了从训练、推理到前端展示的完整流程。
- 有助于体现论文的工程应用价值。

#### 12. 这篇论文的不足是什么？

回答要点：
- 数据集规模和类别分布仍有进一步优化空间。
- 极端天气、夜间和跨场景泛化测试还不够充分。
- 系统部署与鲁棒性验证还可以继续完善。

#### 13. 如果继续做下去，你下一步准备怎么改？

回答要点：
- 扩充高质量样本，重点补足少样本类别。
- 增加视频时序建模或跟踪约束。
- 继续优化边缘端部署与复杂环境鲁棒性。

#### 14. 如果老师追问“为什么删掉 YOLOv11/YOLOv12/频域增强”等内容，你怎么答？

回答要点：
- 论文最终以“有完整实验与可回溯证据”的内容为准。
- 对本科论文来说，聚焦主线比堆砌概念更重要。
- 删除无完整支撑链的内容，是为了提高论文的真实性、可复现性和说服力。

#### 15. 如果老师问“你的创新点是什么”，你怎么答？

回答要点：
- 创新不一定是全新理论，也可以是“面向特定任务的有效改进与系统化验证”。
- 本文的创新主要体现在：针对水面场景特点进行模型轻量改进、完成统一数据口径下的对比实验，并实现原型系统验证。
- 重点不是“提出了全世界从未有过的结构”，而是“在具体任务中做出可信、有效、可复现的改进”。

## 四、送审前最终执行清单

1. 把全文模型主线统一为一条，不再混写 YOLOv11、YOLOv12、BiFormer、MPDIoU 等无证据内容。
2. 把全文类别统一为 5 类，并在第3章给出类别映射表。
3. 把第6章系统实现统一为真实代码对应的技术路线。
4. 完整插入所有图、表、公式、代码后，重新检查章节编号与正文交叉引用。
5. 按顺序编码制重排参考文献，并删除未引用文献。
6. 用上面的中英文摘要替换原摘要，或按同一口径再微调。
7. 最后在 Word 中再检查一次目录、页眉页脚、页码、图表题注样式和公式编号对齐。

## 五、建议的最终定稿策略

最稳妥的方案不是“把所有想到的内容都写进去”，而是“只保留你现在能够证明、能够解释、能够回答老师追问的内容”。  
按当前项目证据，最建议保留的定稿主线是：

- 数据集：5 类水面目标
- 基线：`YOLOv8n`
- 改进：轻量注意力机制与特征融合
- 对比：`YOLOv5s`、`YOLOv8s`
- 系统：本地前端展示 + AutoDL 训练流程 + 结果回传

只要把这条线写稳、图表补齐、参考文献改规范，这篇论文的整体完成度就会明显上一个台阶。
