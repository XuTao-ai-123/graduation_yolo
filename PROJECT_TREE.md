# Project Tree

```text
graduation_yolo/
├─ README.md
├─ PROJECT_TREE.md
├─ experiment_registry.py
├─ src/                     核心训练、推理、评估代码
├─ frontend/                本地展示与推理系统
├─ scripts/
│  ├─ data/                 数据清洗、构建与审计
│  ├─ train/                AutoDL 训练入口
│  ├─ eval/                 结果汇总、对比、证据刷新
│  └─ remote/               同步、恢复、启动、拉回结果
├─ models/
│  ├─ core/                 论文主线模型
│  ├─ baselines/            对比基线模型
│  ├─ ablation/             消融模型
│  ├─ auxiliary/            辅助实验
│  ├─ robustness/           鲁棒性评估结果
│  └─ pretrained/           预训练权重
├─ results/
│  ├─ tables/               实验总表与证据状态
│  ├─ comparisons/          模型对比报告
│  ├─ robustness/           鲁棒性结果
│  ├─ inference/            推理输出
│  └─ logs/                 运行日志
├─ thesis/
│  ├─ proposal/              开题报告
│  ├─ drafts/                论文草稿
│  └─ final/                 终稿
├─ docs/
│  ├─ project/              保留的项目说明
│  └─ archive/              历史说明归档
└─ _archive_cleanup_2026-04-24/  旧文件清理备份
```
