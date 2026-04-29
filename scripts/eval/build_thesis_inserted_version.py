from __future__ import annotations

import csv
from pathlib import Path


PROJECT_ROOT = Path(r"D:\Z\graduation_yolo")
SOURCE_THESIS = PROJECT_ROOT / "thesis" / "drafts" / "thesis_draft_v0.8.md"
OUTPUT_THESIS = PROJECT_ROOT / "thesis" / "final" / "thesis_draft_v0.8_inserted.md"
FIG_DIR = PROJECT_ROOT / "thesis" / "final" / "insert_assets" / "figures"
TABLE_DIR = PROJECT_ROOT / "thesis" / "final" / "insert_assets" / "tables"
SRC_DIR = PROJECT_ROOT / "src"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def insert_after(text: str, marker: str, addition: str) -> str:
    if marker not in text:
        raise ValueError(f"marker not found: {marker[:80]!r}")
    return text.replace(marker, marker + addition, 1)


def insert_before(text: str, marker: str, addition: str) -> str:
    if marker not in text:
        raise ValueError(f"marker not found: {marker[:80]!r}")
    return text.replace(marker, addition + marker, 1)


def image_block(filename: str, caption: str) -> str:
    rel = f"./insert_assets/figures/{filename}"
    return f"\n\n![{caption}]({rel})\n\n{caption}\n"


def formula_block(label: str, latex: str) -> str:
    return f"\n\n{label}\n\n\\[\n{latex}\n\\]\n"


def code_block(title: str, source_path: str, code: str) -> str:
    return (
        f"\n\n{title}\n\n"
        f"文件来源：`{source_path}`\n\n"
        f"```python\n{code.rstrip()}\n```\n"
    )


def markdown_table(title: str, headers: list[str], rows: list[list[str]]) -> str:
    head = "| " + " | ".join(headers) + " |\n"
    sep = "| " + " | ".join(["---"] * len(headers)) + " |\n"
    body = "".join("| " + " | ".join(row) + " |\n" for row in rows)
    return f"\n\n{title}\n\n{head}{sep}{body}"


def csv_to_markdown(path: Path, title: str, rename: dict[str, str] | None = None) -> str:
    rename = rename or {}
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        headers = [rename.get(h, h) for h in reader.fieldnames or []]
        rows = []
        for row in reader:
            rows.append([str(row[h]) for h in reader.fieldnames or []])
    return markdown_table(title, headers, rows)


def extract_between(path: Path, start: str, end: str | None = None) -> str:
    text = read(path)
    s = text.index(start)
    if end is None:
        return text[s:].rstrip()
    e = text.index(end, s)
    return text[s:e].rstrip()


def build_manual_tables() -> dict[str, str]:
    table_5_1 = csv_to_markdown(
        TABLE_DIR / "table_3_split_and_class_distribution.csv",
        "表5-1 数据集统计表",
        {
            "split": "子集",
            "images": "图像数",
            "boxes": "标注框数",
            "ship": "ship",
            "boat": "boat",
            "buoy": "buoy",
            "person": "person",
            "dock": "dock",
        },
    )

    table_5_2 = markdown_table(
        "表5-2 控制变量设计表",
        ["实验组", "主要变更项", "固定项", "说明"],
        [
            ["Baseline", "无结构改动", "数据划分、输入尺寸、优化器、训练轮数一致", "作为所有消融实验参照"],
            ["Attention", "仅切换 ECA/CA/CBAM", "其余训练参数保持一致", "评估注意力机制带来的增益"],
            ["Varifocal", "仅替换分类损失 BCE -> Varifocal", "定位分支与训练配置不变", "评估损失函数替换效果"],
            ["BiFPN", "仅引入 `bifpn_detect` 融合适配器", "Backbone、Head、超参数保持一致", "评估多尺度融合的影响"],
        ],
    )

    table_5_3 = markdown_table(
        "表5-3 评价指标定义表",
        ["指标", "含义", "用途"],
        [
            ["Precision", "预测为正的目标中有多少是真正例", "衡量误检控制能力"],
            ["Recall", "真实目标中有多少被成功检测", "衡量漏检控制能力"],
            ["mAP@0.5", "IoU=0.5 条件下各类别 AP 的平均值", "衡量总体检测精度"],
            ["mAP@0.5:0.95", "IoU 从 0.5 到 0.95 的综合平均 AP", "衡量更严格阈值下的综合性能"],
            ["time(s)", "训练过程总耗时", "作为工程效率参考指标"],
        ],
    )

    table_5_4 = markdown_table(
        "表5-4 主要实验任务与对应脚本表",
        ["任务", "脚本", "主要输出"],
        [
            ["环境体检", "`scripts/remote/autodl_doctor.sh`", "环境状态、数据一致性检查结果"],
            ["基线/阶段训练", "`scripts/train/autodl_run_stage1.sh` 等", "run 目录、`best.pt`、`results.csv`"],
            ["Varifocal 消融", "`scripts/train/autodl_run_stage3_varifocal.sh`", "Varifocal 实验产物"],
            ["BiFPN 组合实验", "`scripts/train/autodl_run_stage4_bifpn.sh`", "CBAM+BiFPN 实验产物"],
            ["结果汇总", "`scripts/eval/summarize_runs.py`", "`experiment_summary.csv`"],
            ["成对对比", "`scripts/eval/compare_runs.py`", "`compare_*.md` 报告"],
        ],
    )

    table_7_1 = markdown_table(
        "表7-1 工具链产物映射表",
        ["模块/脚本", "输入", "输出", "用途"],
        [
            ["`scripts/train/autodl_train.sh`", "数据集、训练参数", "run 目录", "统一训练入口"],
            ["`scripts/eval/summarize_runs.py`", "各 run 的 `results.csv`", "`experiment_summary.csv`", "生成汇总主表"],
            ["`scripts/eval/compare_runs.py`", "汇总表、对比模型对", "`compare_*.md`", "生成成对对比结论"],
            ["`frontend/serve_local.py`", "模型权重、静态前端资源", "本地演示服务", "答辩演示与结果展示"],
            ["`src/export.py`", "`best.pt`", "ONNX / TensorRT 引擎", "部署导出"],
        ],
    )

    table_7_2 = markdown_table(
        "表7-2 导出格式与部署步骤表",
        ["阶段", "工具/脚本", "说明"],
        [
            ["权重准备", "`models/*/weights/best.pt`", "选择主线候选模型作为部署输入"],
            ["ONNX 导出", "`src/export.py --format onnx`", "导出跨平台交换格式模型"],
            ["TensorRT 构建", "TensorRT Engine", "在目标设备构建高性能推理引擎"],
            ["推理评测", "FP16/Engine 推理", "记录时延、吞吐、显存等指标"],
            ["结果回写", "论文表格 / 前端页面", "用于部署分析与答辩展示"],
        ],
    )

    table_7_3 = markdown_table(
        "表7-3 部署评测指标记录模板",
        ["模型", "延迟(ms)", "FPS", "显存占用(MiB)", "功耗(W)", "mAP@0.5", "mAP@0.5:0.95", "备注"],
        [
            ["CBAM", "待实测", "待实测", "待实测", "待实测", "0.95975", "0.67269", "精度优先候选"],
            ["CBAM+BiFPN", "待实测", "待实测", "待实测", "待实测", "0.94901", "0.67664", "高阈值综合性能候选"],
        ],
    )

    return {
        "table_5_1": table_5_1,
        "table_5_2": table_5_2,
        "table_5_3": table_5_3,
        "table_5_4": table_5_4,
        "table_7_1": table_7_1,
        "table_7_2": table_7_2,
        "table_7_3": table_7_3,
    }


def build_code_snippets() -> dict[str, str]:
    attention_code = extract_between(
        SRC_DIR / "attention.py",
        "import math",
        "def _resolve_output_channels",
    )
    neck_code = extract_between(
        SRC_DIR / "neck.py",
        "import os",
        "def _detect_input_channels",
    )
    loss_code = extract_between(
        SRC_DIR / "losses.py",
        "from __future__ import annotations",
        "def build_detection_criterion",
    )
    loss_tail = extract_between(
        SRC_DIR / "losses.py",
        "def build_detection_criterion",
        None,
    )
    return {
        "code_4_1": code_block("代码4-1 注意力模块实现摘录", "src/attention.py", attention_code),
        "code_4_2": code_block("代码4-2 BiFPN 风格检测头融合摘录", "src/neck.py", neck_code),
        "code_4_3": code_block(
            "代码4-3 Varifocal 分类损失切换摘录",
            "src/losses.py",
            (loss_code + "\n\n" + loss_tail).rstrip(),
        ),
    }


def build_inserted_version() -> str:
    text = read(SOURCE_THESIS)
    tables = build_manual_tables()
    codes = build_code_snippets()

    # Chapter 2
    text = insert_after(
        text,
        "对于毕业设计场景，YOLOv8n 在参数规模、速度和改造灵活性之间具有较好平衡，因此本文选择其作为主基线。\n",
        image_block("fig_2_1_yolov8_overview.png", "图2-1 YOLOv8 目标检测网络总体结构示意图"),
    )
    text = insert_after(
        text,
        "在水面场景中，注意力机制的核心价值是抑制非目标区域响应，降低纹理噪声和反光干扰对分类与定位的负面影响。\n",
        image_block("fig_2_2_attention_comparison.png", "图2-2 常见注意力机制结构对比示意图")
        + formula_block(
            "式(2-1) ECA 注意力权重计算公式如下：",
            r"\mathbf{w}=\sigma\left(\operatorname{Conv1D}\left(\operatorname{GAP}(\mathbf{X})\right)\right)\tag{2-1}",
        )
        + formula_block(
            "式(2-2) CA 注意力输出形式如下：",
            r"\mathbf{Y}=\mathbf{X}\odot \mathbf{A}_h \odot \mathbf{A}_w\tag{2-2}",
        )
        + formula_block(
            "式(2-3) CBAM 通道与空间联合注意力如下：",
            r"\mathbf{F}'=M_c(\mathbf{F})\odot \mathbf{F},\qquad \mathbf{F}''=M_s(\mathbf{F}')\odot \mathbf{F}'\tag{2-3}",
        ),
    )
    text = insert_after(
        text,
        "因此，本文将 BiFPN 风格融合作为后续重点验证方向之一。\n",
        image_block("fig_2_3_fusion_comparison.png", "图2-3 FPN、PAN 与 BiFPN 特征融合方式对比图"),
    )

    # Chapter 3
    text = insert_after(
        text,
        "本次质检结果显示：`missing_labels=0`、`orphan_labels=0`、`empty_labels=0`、`bad_rows=0`，说明当前实验数据满足正式训练要求。\n",
        image_block("fig_3_4_annotation_samples.png", "图3-4 数据集类别标注示例图"),
    )
    text = insert_before(
        text,
        "\\[\nb=(x_c,y_c,w,h,c)\n\\]",
        "\n\n式(3-1) YOLO 标注格式定义如下：\n",
    )
    text = insert_before(
        text,
        "| 子集 | 图像数 | 标签数 | 标注框数 | 平均每图标注框 |\n",
        "\n\n表3-1 数据集训练集、验证集与测试集划分统计表\n\n",
    )
    text = insert_after(
        text,
        "上述划分保证了训练、验证、测试口径统一，为后续消融与对比实验提供了可复现基础。\n",
        image_block("fig_3_2_split_distribution.png", "图3-2 数据集训练集、验证集与测试集划分图"),
    )
    text = insert_before(
        text,
        "| 类别 | 标注框数 | 占比 |\n",
        "\n\n表3-2 数据集类别分布统计表\n\n",
    )
    text = insert_after(
        text,
        "该特征会导致两类问题：  \n1. 分类分支偏向高频类别，低频类别召回率易下降。  \n2. 指标在小样本类别上更易波动，需结合损失函数和增强策略共同优化。\n",
        image_block("fig_3_1_class_distribution.png", "图3-1 数据集目标类别标注数量分布图"),
    )
    text = insert_before(
        text,
        "\\[\nr=\\frac{w\\cdot h}{W\\cdot H}\n\\]",
        "\n\n式(3-2) 目标相对面积比定义如下：\n",
    )
    text = insert_after(
        text,
        "在水面场景中，远距离目标对应较小 \\(r\\)，同时受反光、波纹和倒影干扰，特征表达稳定性下降。\n",
        image_block("fig_3_3_box_area_histogram.png", "图3-3 目标尺寸面积分布直方图"),
    )
    text = insert_before(
        text,
        "\\[\n\\mathcal{D}=\\{(x_i,\\mathcal{Y}_i)\\}_{i=1}^{N}\n\\]",
        "\n\n式(3-3) 训练数据集形式化定义如下：\n",
    )
    text = insert_before(
        text,
        "\\[\n\\min_{\\theta}\\ \\mathcal{L}=\n",
        "\n\n式(3-4) 目标检测训练总损失如下：\n",
    )

    # Chapter 4
    text = insert_before(
        text,
        "\\[\n\\mathcal{L}_{base}=\n",
        "\n\n式(4-1) 基线模型损失函数定义如下：\n",
    )
    text = insert_after(
        text,
        "其中 \\(\\mathcal{L}_{bce}\\) 为默认分类损失。后续将在不改变定位分支的前提下，对分类分支与颈部特征建模进行定向增强。\n",
        image_block("fig_4_1_method_overview.png", "图4-1 本文改进方法整体路径示意图"),
    )
    text = insert_before(
        text,
        "\\[\nz_c=\\frac{1}{HW}\\sum_{i=1}^{H}\\sum_{j=1}^{W}X_c(i,j)\n\\]",
        "\n\n式(4-2) ECA 的全局平均池化通道描述如下：\n",
    )
    text = insert_before(
        text,
        "\\[\na=\\sigma(\\text{Conv1D}_k(z)),\\quad Y_c=a_c\\cdot X_c\n\\]",
        "\n\n式(4-3) ECA 的通道权重计算与输出如下：\n",
    )
    text = insert_before(
        text,
        "\\[\nz_h(c,h)=\\frac{1}{W}\\sum_{i=1}^{W}X_c(h,i),\\quad\nz_w(c,w)=\\frac{1}{H}\\sum_{j=1}^{H}X_c(j,w)\n\\]",
        "\n\n式(4-4) CA 的方向池化表示如下：\n",
    )
    text = insert_before(
        text,
        "\\[\nY_c(i,j)=X_c(i,j)\\cdot a_h(c,i)\\cdot a_w(c,j)\n\\]",
        "\n\n式(4-5) CA 的输出重标定形式如下：\n",
    )
    text = insert_before(
        text,
        "\\[\nM_c(F)=\\sigma(\\text{MLP}(\\text{AvgPool}(F))+\\text{MLP}(\\text{MaxPool}(F)))\n\\]",
        "\n\n式(4-6) CBAM 的通道注意力计算如下：\n",
    )
    text = insert_before(
        text,
        "\\[\nF'=M_c(F)\\odot F\n\\]",
        "\n\n式(4-7) CBAM 的通道增强输出如下：\n",
    )
    text = insert_before(
        text,
        "\\[\nM_s(F')=\\sigma(f^{7\\times7}([\\text{AvgPool}(F');\\text{MaxPool}(F')]))\n\\]",
        "\n\n式(4-8) CBAM 的空间注意力计算如下：\n",
    )
    text = insert_before(
        text,
        "\\[\nF''=M_s(F')\\odot F'\n\\]",
        "\n\n式(4-9) CBAM 的最终特征输出如下：\n",
    )
    text = insert_after(
        text,
        "其中 \\(\\odot\\) 表示逐元素乘法。CBAM 对复杂背景抑制更充分，但计算开销略高于 ECA。\n",
        image_block("fig_4_2_attention_insertion.png", "图4-2 注意力模块在 Neck 关键层的插入位置示意图")
        + codes["code_4_1"],
    )
    text = insert_before(
        text,
        "\\[\n\\tilde{w}_i=\\text{ReLU}(w_i),\\quad\n\\alpha_i=\\frac{\\tilde{w}_i}{\\varepsilon+\\sum_j \\tilde{w}_j}\n\\]",
        "\n\n式(4-10) BiFPN 融合权重归一化形式如下：\n",
    )
    text = insert_before(
        text,
        "\\[\nF_{out}=\\sum_i \\alpha_i\\cdot \\text{Resize}(F_i)\n\\]",
        "\n\n式(4-11) BiFPN 风格融合输出如下：\n",
    )
    text = insert_after(
        text,
        "该结构通过学习不同尺度贡献权重，缓解固定加和带来的信息不匹配问题，理论上更利于远距离小目标检测。\n",
        codes["code_4_2"],
    )
    text = insert_before(
        text,
        "\\[\n\\mathcal{L}_{vfl}(p,q)=\n",
        "\n\n式(4-12) Varifocal 分类损失定义如下：\n",
    )
    text = insert_after(
        text,
        "与 BCE 相比，VFL 对高质量正样本赋予更强监督，同时抑制大量低质量负样本对训练的干扰。\n",
        codes["code_4_3"],
    )

    # Chapter 5
    text = insert_after(
        text,
        "2. 表 5-1 数据集统计表（图像数、框数、类别分布）。  \n",
        image_block("fig_5_1_dataset_pipeline.png", "图5-1 数据集来源与处理流程图")
        + tables["table_5_1"],
    )
    text = insert_after(
        text,
        "1. 表 5-2 控制变量设计表（实验组、变更项、固定项、说明）。  \n",
        tables["table_5_2"],
    )
    text = insert_after(
        text,
        "为保证终稿严谨性，后续将补充“统一 test split + best.pt 复评”主表，作为最终论文口径。\n",
        formula_block(
            "式(5-1) Precision 的计算公式如下：",
            r"\mathrm{Precision}=\frac{TP}{TP+FP}\tag{5-1}",
        )
        + formula_block(
            "式(5-2) Recall 的计算公式如下：",
            r"\mathrm{Recall}=\frac{TP}{TP+FN}\tag{5-2}",
        )
        + formula_block(
            "式(5-3) mAP 的计算公式如下：",
            r"\mathrm{mAP}=\frac{1}{C}\sum_{c=1}^{C}AP_c\tag{5-3}",
        ),
    )
    text = insert_after(
        text,
        "1. 表 5-3 评价指标定义表（指标含义、计算方式、用途）。  \n",
        tables["table_5_3"],
    )
    text = insert_after(
        text,
        "2. 表 5-4 主要实验任务与对应脚本表。  \n",
        image_block("fig_5_2_experiment_flow.png", "图5-2 实验执行流程图")
        + tables["table_5_4"],
    )

    # Chapter 6
    text = insert_after(
        text,
        "### 6.1 注意力消融结果\n",
        "\n表6-1 注意力机制消融实验结果表\n",
    )
    text = insert_after(
        text,
        "为评估损失函数替换效果，本文将 `yolov8n_varifocal3` 与 `yolov8n_base3`、`yolov8n_cbam_neck` 进行同口径对比：\n",
        "\n表6-2 Varifocal 损失消融实验结果表\n",
    )
    text = insert_after(
        text,
        "`yolov8n_varifocal3` 的类别级结果如下：\n",
        "\n表6-3 Varifocal 类别级评估结果表\n",
    )
    text = insert_after(
        text,
        "在注意力主线基础上，进一步评估 `yolov8n_cbam_neck_bifpn`：\n",
        "\n表6-4 CBAM 与 CBAM+BiFPN 组合实验结果表\n",
    )
    text = insert_after(
        text,
        "结论：BiFPN 在高阈值综合指标（mAP@0.5:0.95）上有提升，并降低了训练时长，但牺牲了 mAP@0.5 与 Precision。\n",
        image_block("fig_6_1_experiment_map.png", "图6-1 不同模型检测精度对比图")
        + image_block("fig_6_2_experiment_pr.png", "图6-2 不同模型 Precision 与 Recall 对比图"),
    )

    # Chapter 7
    text = insert_after(
        text,
        "通过统一入口脚本，能够保证不同阶段实验的执行方式一致，减少人工命令差异导致的口径偏移。\n",
        image_block("fig_7_1_system_architecture.png", "图7-1 项目系统代码结构与产物关系图"),
    )
    text = insert_after(
        text,
        "3. 表 7-1 工具链产物映射表（脚本、输入、输出、用途）。  \n",
        image_block("fig_7_2_toolchain_flow.png", "图7-2 训练与评估工具链调用关系图")
        + tables["table_7_1"],
    )
    text = insert_after(
        text,
        "3. 表 7-3 部署评测指标定义与记录模板。  \n",
        image_block("fig_7_3_deployment_pipeline.png", "图7-3 模型导出与部署验证流程图")
        + tables["table_7_2"]
        + tables["table_7_3"],
    )

    return text


def main() -> None:
    content = build_inserted_version()
    write(OUTPUT_THESIS, content)
    print(OUTPUT_THESIS)


if __name__ == "__main__":
    main()
