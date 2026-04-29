# 论文插入材料说明

本目录只包含“可直接插入论文”的素材，不涉及对原正文的改写。

## figures/

- `fig_2_1_yolov8_overview.png`：图2-1 YOLOv8 目标检测网络总体结构示意图
- `fig_2_2_attention_comparison.png`：图2-2 常见注意力机制结构对比示意图
- `fig_2_3_fusion_comparison.png`：图2-3 FPN、PAN 与 BiFPN 特征融合方式对比图
- `fig_3_1_class_distribution.png`：图3-1 数据集目标类别标注数量分布图
- `fig_3_2_split_distribution.png`：图3-2 数据集训练集、验证集与测试集划分图
- `fig_3_3_box_area_histogram.png`：图3-3 目标尺寸面积分布直方图
- `fig_3_4_annotation_samples.png`：图3-4 数据集类别标注示例图
- `fig_4_1_method_overview.png`：图4-1 本文改进方法整体路径示意图
- `fig_4_2_attention_insertion.png`：图4-2 注意力模块在 Neck 关键层的插入位置示意图
- `fig_5_1_dataset_pipeline.png`：图5-1 数据集来源与处理流程图
- `fig_5_2_experiment_flow.png`：图5-2 实验执行流程图
- `fig_6_1_experiment_map.png`：图6-1 不同模型检测精度对比图
- `fig_6_2_experiment_pr.png`：图6-2 不同模型Precision与Recall对比图
- `fig_7_1_system_architecture.png`：图7-1 项目系统代码结构与产物关系图
- `fig_7_2_toolchain_flow.png`：图7-2 训练与评估工具链调用关系图
- `fig_7_3_deployment_pipeline.png`：图7-3 模型导出与部署验证流程图

## tables/

- `table_3_split_and_class_distribution.csv`：第3章数据划分与类别统计表
- `table_3_class_box_distribution.csv`：第3章类别框数量与占比表
- `table_3_sample_box_records.csv`：第3章样本框记录明细
- `table_5_experiment_metrics.csv`：第5章实验结果全表
- `table_5_main_results_for_paper.csv`：第5章论文插表精简版

## docs/

- `formula_insert_pack.md`：可插入论文的LaTeX公式
- `code_insert_pack.md`：可插入论文的代码摘录

## 数据来源

- 数据集：`D:\Z\data\yolo_format`
- 实验汇总：`results/experiment_summary.csv`
- 源码：`src/attention.py`、`src/neck.py`、`src/losses.py`
