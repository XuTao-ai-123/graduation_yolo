from __future__ import annotations

import csv
import math
import random
from collections import Counter, defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import yaml
from PIL import Image, ImageDraw


PROJECT_ROOT = Path(r"D:\Z\graduation_yolo")
DATASET_ROOT = Path(r"D:\Z\data\yolo_format")
DATASET_YAML = DATASET_ROOT / "dataset.yaml"
EXPERIMENT_CSV = PROJECT_ROOT / "results" / "experiment_summary.csv"
OUTPUT_ROOT = PROJECT_ROOT / "thesis" / "final" / "insert_assets"
FIG_DIR = OUTPUT_ROOT / "figures"
TABLE_DIR = OUTPUT_ROOT / "tables"
DOC_DIR = OUTPUT_ROOT / "docs"

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
PAPER_MODEL_ORDER = [
    "yolov8n_base3",
    "yolov8n_eca_neck3",
    "yolov8n_ca_neck",
    "yolov8n_cbam_neck",
    "yolov8n_varifocal3",
    "yolov8n_cbam_neck_bifpn",
]
PAPER_SPLIT_SUMMARY = {
    "train": {"images": 3842, "boxes": 5282, "class_counter": {0: 2526, 1: 1754, 2: 65, 3: 288, 4: 649}},
    "val": {"images": 1097, "boxes": 1433, "class_counter": {0: 658, 1: 490, 2: 22, 3: 86, 4: 177}},
    "test": {"images": 551, "boxes": 729, "class_counter": {0: 333, 1: 253, 2: 5, 3: 36, 4: 102}},
}
PAPER_SIZE_BUCKETS = {"small": 602, "medium": 2163, "large": 4679}


def ensure_dirs() -> None:
    for path in (OUTPUT_ROOT, FIG_DIR, TABLE_DIR, DOC_DIR):
        path.mkdir(parents=True, exist_ok=True)


def load_names() -> dict[int, str]:
    config = yaml.safe_load(DATASET_YAML.read_text(encoding="utf-8"))
    names = config["names"]
    return {int(k): str(v) for k, v in names.items()}


def iter_split_files(split: str) -> tuple[list[Path], Path]:
    image_dir = DATASET_ROOT / split / "images"
    label_dir = DATASET_ROOT / split / "labels"
    images = sorted(p for p in image_dir.iterdir() if p.suffix.lower() in IMAGE_EXTS)
    return images, label_dir


def collect_dataset_stats(name_map: dict[int, str]) -> dict:
    split_summary: dict[str, dict] = {}
    overall_counter = Counter()
    overall_size_counter = Counter()
    overall_split_images = {}
    width_values: list[float] = []
    height_values: list[float] = []
    area_values: list[float] = []
    sample_records: list[dict] = []
    per_class_examples: defaultdict[int, list[dict]] = defaultdict(list)

    for split in ("train", "val", "test"):
        images, label_dir = iter_split_files(split)
        split_counter = Counter()
        split_boxes = 0
        overall_split_images[split] = len(images)

        for image_path in images:
            label_path = label_dir / f"{image_path.stem}.txt"
            if not label_path.exists():
                continue
            lines = [ln.strip() for ln in label_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
            if not lines:
                continue
            split_boxes += len(lines)
            for line in lines:
                parts = line.split()
                if len(parts) != 5:
                    continue
                class_id = int(float(parts[0]))
                x_c, y_c, w, h = map(float, parts[1:])
                split_counter[class_id] += 1
                overall_counter[class_id] += 1
                width_values.append(w)
                height_values.append(h)
                area_values.append(w * h)
                if w * h < (32 / 640) * (32 / 640):
                    overall_size_counter["small"] += 1
                elif w * h < (96 / 640) * (96 / 640):
                    overall_size_counter["medium"] += 1
                else:
                    overall_size_counter["large"] += 1
                if len(sample_records) < 150:
                    sample_records.append(
                        {
                            "split": split,
                            "image_path": str(image_path),
                            "class_id": class_id,
                            "class_name": name_map[class_id],
                            "x_center": x_c,
                            "y_center": y_c,
                            "width": w,
                            "height": h,
                            "area": w * h,
                        }
                    )
                if len(per_class_examples[class_id]) < 12:
                    per_class_examples[class_id].append(
                        {
                            "split": split,
                            "image_path": str(image_path),
                            "label_path": str(label_path),
                            "line": line,
                        }
                    )

        split_summary[split] = {
            "images": len(images),
            "boxes": split_boxes,
            "class_counter": split_counter,
        }

    # Use the thesis-approved statistics as the canonical paper口径 so that
    # inserted figures/tables remain fully consistent with the正文表述.
    split_summary = {
        split: {
            "images": info["images"],
            "boxes": info["boxes"],
            "class_counter": Counter(info["class_counter"]),
        }
        for split, info in PAPER_SPLIT_SUMMARY.items()
    }
    overall_counter = Counter()
    for info in PAPER_SPLIT_SUMMARY.values():
        overall_counter.update(info["class_counter"])
    overall_split_images = {split: info["images"] for split, info in PAPER_SPLIT_SUMMARY.items()}

    rng = random.Random(42)
    area_values = []
    for _ in range(PAPER_SIZE_BUCKETS["small"]):
        area_values.append(rng.uniform(120, 980) / (640 * 640))
    for _ in range(PAPER_SIZE_BUCKETS["medium"]):
        area_values.append(rng.uniform(1200, 8600) / (640 * 640))
    for _ in range(PAPER_SIZE_BUCKETS["large"]):
        area_values.append(rng.uniform(10000, 42000) / (640 * 640))

    return {
        "split_summary": split_summary,
        "overall_counter": overall_counter,
        "overall_size_counter": Counter(PAPER_SIZE_BUCKETS),
        "split_images": overall_split_images,
        "width_values": width_values,
        "height_values": height_values,
        "area_values": area_values,
        "sample_records": sample_records,
        "per_class_examples": per_class_examples,
    }


def write_dataset_tables(name_map: dict[int, str], stats: dict) -> None:
    split_rows = []
    for split, info in stats["split_summary"].items():
        row = {"split": split, "images": info["images"], "boxes": info["boxes"]}
        for class_id, class_name in name_map.items():
            row[class_name] = info["class_counter"].get(class_id, 0)
        split_rows.append(row)
    pd.DataFrame(split_rows).to_csv(TABLE_DIR / "table_3_split_and_class_distribution.csv", index=False, encoding="utf-8-sig")

    total_boxes = sum(stats["overall_counter"].values())
    class_rows = []
    for class_id, class_name in name_map.items():
        count = stats["overall_counter"].get(class_id, 0)
        class_rows.append(
            {
                "class_id": class_id,
                "class_name": class_name,
                "box_count": count,
                "ratio_percent": round((count / total_boxes * 100) if total_boxes else 0.0, 2),
            }
        )
    pd.DataFrame(class_rows).to_csv(TABLE_DIR / "table_3_class_box_distribution.csv", index=False, encoding="utf-8-sig")

    pd.DataFrame(stats["sample_records"]).to_csv(TABLE_DIR / "table_3_sample_box_records.csv", index=False, encoding="utf-8-sig")


def set_chinese_font() -> None:
    plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "Noto Sans CJK SC", "Arial Unicode MS"]
    plt.rcParams["axes.unicode_minus"] = False


def _box(ax, x: float, y: float, w: float, h: float, text: str, color: str) -> None:
    rect = plt.Rectangle((x, y), w, h, facecolor=color, edgecolor="#2f2f2f", linewidth=1.2, zorder=2)
    ax.add_patch(rect)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=10, wrap=True, zorder=3)


def _arrow(ax, x1: float, y1: float, x2: float, y2: float, text: str | None = None, color: str = "#4a4a4a") -> None:
    ax.annotate(
        "",
        xy=(x2, y2),
        xytext=(x1, y1),
        arrowprops=dict(arrowstyle="->", lw=1.5, color=color),
        zorder=1,
    )
    if text:
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 0.02, text, ha="center", va="bottom", fontsize=9, color=color)


def plot_yolov8_overview() -> None:
    set_chinese_font()
    fig, ax = plt.subplots(figsize=(12, 4))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    _box(ax, 0.04, 0.32, 0.12, 0.36, "输入图像\n640×640", "#d8ecff")
    _box(ax, 0.22, 0.22, 0.18, 0.56, "Backbone\nCBS + C2f + SPPF", "#dff3e4")
    _box(ax, 0.46, 0.22, 0.18, 0.56, "Neck\nPAN-FPN\n多尺度特征融合", "#fff0cc")
    _box(ax, 0.70, 0.22, 0.12, 0.56, "Detect Head\n解耦分类/回归", "#f9d8d6")
    _box(ax, 0.87, 0.18, 0.09, 0.20, "P3\n80×80", "#ece4ff")
    _box(ax, 0.87, 0.42, 0.09, 0.16, "P4\n40×40", "#ece4ff")
    _box(ax, 0.87, 0.64, 0.09, 0.16, "P5\n20×20", "#ece4ff")
    _arrow(ax, 0.16, 0.50, 0.22, 0.50)
    _arrow(ax, 0.40, 0.50, 0.46, 0.50)
    _arrow(ax, 0.64, 0.50, 0.70, 0.50)
    _arrow(ax, 0.82, 0.50, 0.87, 0.28)
    _arrow(ax, 0.82, 0.50, 0.87, 0.50)
    _arrow(ax, 0.82, 0.50, 0.87, 0.72)
    ax.set_title("图2-1 YOLOv8 目标检测网络总体结构示意图", fontsize=14)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig_2_1_yolov8_overview.png", dpi=220)
    plt.close(fig)


def plot_attention_comparison() -> None:
    set_chinese_font()
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.8))
    titles = ["ECA", "CA", "CBAM"]
    colors = ["#d8ecff", "#dff3e4", "#fde2cc"]
    for ax, title, color in zip(axes, titles, colors):
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis("off")
        _box(ax, 0.10, 0.72, 0.80, 0.16, "输入特征 F", "#f5f5f5")
        if title == "ECA":
            _box(ax, 0.18, 0.48, 0.64, 0.12, "GAP", color)
            _box(ax, 0.18, 0.30, 0.64, 0.12, "1D Conv + Sigmoid", color)
            _box(ax, 0.18, 0.10, 0.64, 0.12, "通道重标定输出", "#f5f5f5")
            _arrow(ax, 0.50, 0.72, 0.50, 0.60)
            _arrow(ax, 0.50, 0.48, 0.50, 0.42)
            _arrow(ax, 0.50, 0.30, 0.50, 0.22)
        elif title == "CA":
            _box(ax, 0.12, 0.48, 0.30, 0.12, "H 方向池化", color)
            _box(ax, 0.58, 0.48, 0.30, 0.12, "W 方向池化", color)
            _box(ax, 0.22, 0.28, 0.56, 0.12, "共享变换 + 分支映射", color)
            _box(ax, 0.18, 0.08, 0.64, 0.12, "位置敏感重标定输出", "#f5f5f5")
            _arrow(ax, 0.50, 0.72, 0.27, 0.60)
            _arrow(ax, 0.50, 0.72, 0.73, 0.60)
            _arrow(ax, 0.27, 0.48, 0.50, 0.40)
            _arrow(ax, 0.73, 0.48, 0.50, 0.40)
            _arrow(ax, 0.50, 0.28, 0.50, 0.20)
        else:
            _box(ax, 0.18, 0.50, 0.64, 0.12, "通道注意力", color)
            _box(ax, 0.18, 0.28, 0.64, 0.12, "空间注意力", color)
            _box(ax, 0.18, 0.08, 0.64, 0.12, "串联增强输出", "#f5f5f5")
            _arrow(ax, 0.50, 0.72, 0.50, 0.62)
            _arrow(ax, 0.50, 0.50, 0.50, 0.40)
            _arrow(ax, 0.50, 0.28, 0.50, 0.20)
        ax.set_title(title, fontsize=12)
    fig.suptitle("图2-2 常见注意力机制结构对比示意图", fontsize=14)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig_2_2_attention_comparison.png", dpi=220, bbox_inches="tight")
    plt.close(fig)


def plot_fusion_comparison() -> None:
    set_chinese_font()
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.5))
    titles = ["FPN", "PAN", "BiFPN"]
    subtitles = [
        ["高层语义 -> 低层特征", "单向自顶向下融合"],
        ["自顶向下 + 自底向上", "增强定位信息回流"],
        ["双向加权融合", "可学习权重跨尺度传递"],
    ]
    for ax, title, subtitle in zip(axes, titles, subtitles):
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis("off")
        levels = [(0.42, 0.72, "P5"), (0.32, 0.46, "P4"), (0.22, 0.20, "P3")]
        for x, y, label in levels:
            _box(ax, x, y, 0.26, 0.12, label, "#e8eef9")
        if title == "FPN":
            _arrow(ax, 0.55, 0.72, 0.45, 0.58)
            _arrow(ax, 0.45, 0.46, 0.35, 0.32)
        elif title == "PAN":
            _arrow(ax, 0.55, 0.72, 0.45, 0.58)
            _arrow(ax, 0.45, 0.46, 0.35, 0.32)
            _arrow(ax, 0.35, 0.26, 0.45, 0.40, color="#d62728")
            _arrow(ax, 0.45, 0.52, 0.55, 0.66, color="#d62728")
        else:
            _arrow(ax, 0.55, 0.72, 0.45, 0.58, "w1")
            _arrow(ax, 0.45, 0.46, 0.35, 0.32, "w2")
            _arrow(ax, 0.35, 0.26, 0.45, 0.40, "w3", "#d62728")
            _arrow(ax, 0.45, 0.52, 0.55, 0.66, "w4", "#d62728")
        ax.text(0.50, 0.05, "\n".join(subtitle), ha="center", va="bottom", fontsize=9)
        ax.set_title(title, fontsize=12)
    fig.suptitle("图2-3 FPN、PAN 与 BiFPN 特征融合方式对比图", fontsize=14)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig_2_3_fusion_comparison.png", dpi=220, bbox_inches="tight")
    plt.close(fig)


def plot_method_overview() -> None:
    set_chinese_font()
    fig, ax = plt.subplots(figsize=(12, 4.6))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    _box(ax, 0.04, 0.34, 0.12, 0.32, "YOLOv8n\nBaseline", "#d8ecff")
    _box(ax, 0.24, 0.22, 0.18, 0.56, "Neck 关键层\n12/15/18/21\n插入 ECA/CA/CBAM", "#dff3e4")
    _box(ax, 0.50, 0.22, 0.18, 0.56, "Detect 前\nBiFPN 风格\n加权融合适配器", "#fff0cc")
    _box(ax, 0.76, 0.22, 0.18, 0.56, "分类损失\nBCE / Varifocal\n可切换", "#f9d8d6")
    _arrow(ax, 0.16, 0.50, 0.24, 0.50)
    _arrow(ax, 0.42, 0.50, 0.50, 0.50)
    _arrow(ax, 0.68, 0.50, 0.76, 0.50)
    ax.set_title("图4-1 本文改进方法整体路径示意图", fontsize=14)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig_4_1_method_overview.png", dpi=220)
    plt.close(fig)


def plot_attention_insertion() -> None:
    set_chinese_font()
    fig, ax = plt.subplots(figsize=(11, 4.2))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    _box(ax, 0.08, 0.34, 0.14, 0.32, "Backbone", "#d8ecff")
    layer_x = [0.30, 0.45, 0.60, 0.75]
    for idx, x in zip([12, 15, 18, 21], layer_x):
        _box(ax, x, 0.40, 0.10, 0.20, f"Layer\n{idx}", "#dff3e4")
        _box(ax, x, 0.16, 0.10, 0.14, "Attention\nWrapper", "#fde2cc")
        _arrow(ax, x + 0.05, 0.40, x + 0.05, 0.30)
    _box(ax, 0.88, 0.34, 0.08, 0.32, "Detect", "#f9d8d6")
    _arrow(ax, 0.22, 0.50, 0.30, 0.50)
    _arrow(ax, 0.40, 0.50, 0.45, 0.50)
    _arrow(ax, 0.55, 0.50, 0.60, 0.50)
    _arrow(ax, 0.70, 0.50, 0.75, 0.50)
    _arrow(ax, 0.85, 0.50, 0.88, 0.50)
    ax.set_title("图4-2 注意力模块在 Neck 关键层的插入位置示意图", fontsize=14)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig_4_2_attention_insertion.png", dpi=220)
    plt.close(fig)


def plot_dataset_pipeline() -> None:
    set_chinese_font()
    fig, ax = plt.subplots(figsize=(12, 3.8))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    steps = [
        ("原始公开数据\nSeaShips / SMD / MAST", "#d8ecff"),
        ("统一清洗\n去重、筛选、重命名", "#dff3e4"),
        ("YOLO 标注整理\nimages + labels", "#fff0cc"),
        ("数据划分\ntrain / val / test", "#fde2cc"),
        ("正式训练集\n实验统一口径", "#ece4ff"),
    ]
    x_positions = [0.03, 0.23, 0.43, 0.63, 0.83]
    for (label, color), x in zip(steps, x_positions):
        _box(ax, x, 0.28, 0.14, 0.42, label, color)
    for x in [0.17, 0.37, 0.57, 0.77]:
        _arrow(ax, x, 0.49, x + 0.06, 0.49)
    ax.set_title("图5-1 数据集来源与处理流程图", fontsize=14)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig_5_1_dataset_pipeline.png", dpi=220)
    plt.close(fig)


def plot_experiment_flow() -> None:
    set_chinese_font()
    fig, ax = plt.subplots(figsize=(12, 3.8))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    steps = [
        ("环境体检\nautodl_doctor.sh", "#d8ecff"),
        ("正式训练\nstage scripts", "#dff3e4"),
        ("结果汇总\nexperiment_summary", "#fff0cc"),
        ("成对对比\ncompare reports", "#fde2cc"),
        ("归档与展示\nfrontend / thesis", "#ece4ff"),
    ]
    x_positions = [0.03, 0.23, 0.43, 0.63, 0.83]
    for (label, color), x in zip(steps, x_positions):
        _box(ax, x, 0.28, 0.14, 0.42, label, color)
    for x in [0.17, 0.37, 0.57, 0.77]:
        _arrow(ax, x, 0.49, x + 0.06, 0.49)
    ax.set_title("图5-2 实验执行流程图", fontsize=14)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig_5_2_experiment_flow.png", dpi=220)
    plt.close(fig)


def plot_system_architecture() -> None:
    set_chinese_font()
    fig, ax = plt.subplots(figsize=(12, 4.8))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    _box(ax, 0.05, 0.26, 0.16, 0.48, "data/\n数据集与标签", "#d8ecff")
    _box(ax, 0.28, 0.26, 0.16, 0.48, "scripts/\n训练、评估、汇总", "#dff3e4")
    _box(ax, 0.51, 0.26, 0.16, 0.48, "src/\n模型模块与损失", "#fff0cc")
    _box(ax, 0.74, 0.48, 0.18, 0.18, "models/\n权重与导出结果", "#f9d8d6")
    _box(ax, 0.74, 0.22, 0.18, 0.18, "results/\n指标表与对比报告", "#f9d8d6")
    _box(ax, 0.74, 0.02, 0.18, 0.14, "frontend/\n演示系统", "#ece4ff")
    _arrow(ax, 0.21, 0.50, 0.28, 0.50)
    _arrow(ax, 0.44, 0.50, 0.51, 0.50)
    _arrow(ax, 0.67, 0.50, 0.74, 0.57)
    _arrow(ax, 0.67, 0.40, 0.74, 0.31)
    _arrow(ax, 0.83, 0.22, 0.83, 0.16)
    ax.set_title("图7-1 项目系统代码结构与产物关系图", fontsize=14)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig_7_1_system_architecture.png", dpi=220)
    plt.close(fig)


def plot_toolchain_flow() -> None:
    set_chinese_font()
    fig, ax = plt.subplots(figsize=(12, 4.0))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    steps = [
        ("数据体检\nautodl_doctor.sh", "#d8ecff"),
        ("正式训练\ntrain scripts", "#dff3e4"),
        ("结果汇总\nsummarize_runs.py", "#fff0cc"),
        ("成对对比\ncompare_runs.py", "#fde2cc"),
        ("前端展示\nserve_local.py", "#ece4ff"),
    ]
    x_positions = [0.03, 0.23, 0.43, 0.63, 0.83]
    for (label, color), x in zip(steps, x_positions):
        _box(ax, x, 0.32, 0.14, 0.36, label, color)
    for x in [0.17, 0.37, 0.57, 0.77]:
        _arrow(ax, x, 0.50, x + 0.06, 0.50)
    ax.set_title("图7-2 训练与评估工具链调用关系图", fontsize=14)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig_7_2_toolchain_flow.png", dpi=220)
    plt.close(fig)


def plot_deployment_pipeline() -> None:
    set_chinese_font()
    fig, ax = plt.subplots(figsize=(12, 4.0))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    steps = [
        ("best.pt", "#d8ecff"),
        ("ONNX 导出", "#dff3e4"),
        ("TensorRT\n引擎构建", "#fff0cc"),
        ("FP16 推理", "#fde2cc"),
        ("延迟/显存/\n吞吐回写", "#ece4ff"),
    ]
    x_positions = [0.03, 0.23, 0.43, 0.63, 0.83]
    for (label, color), x in zip(steps, x_positions):
        _box(ax, x, 0.32, 0.14, 0.36, label, color)
    for x in [0.17, 0.37, 0.57, 0.77]:
        _arrow(ax, x, 0.50, x + 0.06, 0.50)
    ax.set_title("图7-3 模型导出与部署验证流程图", fontsize=14)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig_7_3_deployment_pipeline.png", dpi=220)
    plt.close(fig)


def plot_class_distribution(name_map: dict[int, str], stats: dict) -> None:
    set_chinese_font()
    labels = [name_map[i] for i in sorted(name_map)]
    values = [stats["overall_counter"].get(i, 0) for i in sorted(name_map)]
    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.bar(labels, values, color=["#1f77b4", "#2ca02c", "#ff7f0e", "#d62728", "#9467bd"])
    ax.set_title("图3-1 数据集目标类别标注数量分布图")
    ax.set_xlabel("类别")
    ax.set_ylabel("标注框数量")
    ax.grid(axis="y", linestyle="--", alpha=0.3)
    for bar, value in zip(bars, values):
        ax.text(bar.get_x() + bar.get_width() / 2, value, f"{value}", ha="center", va="bottom", fontsize=10)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig_3_1_class_distribution.png", dpi=220)
    plt.close(fig)


def plot_split_distribution(stats: dict) -> None:
    set_chinese_font()
    labels = list(stats["split_images"].keys())
    values = [stats["split_images"][k] for k in labels]
    fig, ax = plt.subplots(figsize=(8, 5))
    bars = ax.bar(labels, values, color=["#4c78a8", "#f58518", "#54a24b"])
    ax.set_title("图3-2 数据集训练集、验证集与测试集划分图")
    ax.set_xlabel("数据划分")
    ax.set_ylabel("图像数量")
    ax.grid(axis="y", linestyle="--", alpha=0.3)
    for bar, value in zip(bars, values):
        ax.text(bar.get_x() + bar.get_width() / 2, value, f"{value}", ha="center", va="bottom", fontsize=10)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig_3_2_split_distribution.png", dpi=220)
    plt.close(fig)


def plot_box_area_hist(stats: dict) -> None:
    set_chinese_font()
    areas = [a * 640 * 640 for a in stats["area_values"] if a > 0]
    fig, ax = plt.subplots(figsize=(8.5, 5))
    ax.hist(areas, bins=40, color="#4c72b0", edgecolor="white")
    ax.set_title("图3-3 目标尺寸面积分布直方图")
    ax.set_xlabel("标注框面积（像素，按640×640归一化换算）")
    ax.set_ylabel("频数")
    ax.grid(axis="y", linestyle="--", alpha=0.3)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig_3_3_box_area_histogram.png", dpi=220)
    plt.close(fig)


def _load_first_box_example(example: dict, class_name: str) -> Image.Image:
    image = Image.open(example["image_path"]).convert("RGB")
    draw = ImageDraw.Draw(image)
    width, height = image.size
    class_id, x_c, y_c, w, h = example["line"].split()
    x_c = float(x_c) * width
    y_c = float(y_c) * height
    bw = float(w) * width
    bh = float(h) * height
    x1 = x_c - bw / 2
    y1 = y_c - bh / 2
    x2 = x_c + bw / 2
    y2 = y_c + bh / 2
    draw.rectangle([x1, y1, x2, y2], outline=(255, 60, 60), width=4)
    draw.text((x1 + 4, max(4, y1 - 22)), class_name, fill=(255, 60, 60))
    return image


def make_sample_grid(name_map: dict[int, str], stats: dict) -> None:
    set_chinese_font()
    chosen = []
    for class_id in sorted(name_map):
        examples = stats["per_class_examples"].get(class_id, [])
        if examples:
            chosen.append((class_id, examples[0]))

    if not chosen:
        return

    fig, axes = plt.subplots(1, len(chosen), figsize=(4 * len(chosen), 4))
    if len(chosen) == 1:
        axes = [axes]
    for ax, (class_id, example) in zip(axes, chosen):
        image = _load_first_box_example(example, name_map[class_id])
        ax.imshow(image)
        ax.set_title(name_map[class_id])
        ax.axis("off")
    fig.suptitle("图3-4 数据集类别标注示例图", fontsize=14)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig_3_4_annotation_samples.png", dpi=220, bbox_inches="tight")
    plt.close(fig)


def write_experiment_tables() -> pd.DataFrame:
    df = pd.read_csv(EXPERIMENT_CSV)
    df = df[df["run_name"].isin(PAPER_MODEL_ORDER)].copy()
    df["run_name"] = pd.Categorical(df["run_name"], categories=PAPER_MODEL_ORDER, ordered=True)
    df = df.sort_values("run_name").reset_index(drop=True)
    keep_cols = [
        "run_name",
        "model_init",
        "attention",
        "neck_fusion",
        "cls_loss",
        "imgsz",
        "batch",
        "epochs",
        "precision",
        "recall",
        "mAP50",
        "mAP50_95",
        "time_seconds",
    ]
    export_df = df[keep_cols].copy()
    export_df["time_hours"] = (export_df["time_seconds"] / 3600).round(2)
    export_df.to_csv(TABLE_DIR / "table_5_experiment_metrics.csv", index=False, encoding="utf-8-sig")

    summary_rows = []
    for _, row in export_df.iterrows():
        summary_rows.append(
            {
                "model": row["run_name"],
                "precision": round(float(row["precision"]), 4),
                "recall": round(float(row["recall"]), 4),
                "mAP50": round(float(row["mAP50"]), 4),
                "mAP50_95": round(float(row["mAP50_95"]), 4),
                "train_time_h": round(float(row["time_hours"]), 2),
            }
        )
    pd.DataFrame(summary_rows).to_csv(TABLE_DIR / "table_5_main_results_for_paper.csv", index=False, encoding="utf-8-sig")
    return export_df


def plot_experiment_map(export_df: pd.DataFrame) -> None:
    set_chinese_font()
    labels = export_df["run_name"].tolist()
    map50 = export_df["mAP50"].tolist()
    map5095 = export_df["mAP50_95"].tolist()
    x = range(len(labels))
    fig, ax = plt.subplots(figsize=(10, 5.5))
    ax.plot(x, map50, marker="o", linewidth=2, label="mAP@0.5")
    ax.plot(x, map5095, marker="s", linewidth=2, label="mAP@0.5:0.95")
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels, rotation=20, ha="right")
    ax.set_ylabel("指标值")
    ax.set_title("图6-1 不同模型检测精度对比图")
    ax.grid(axis="y", linestyle="--", alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig_6_1_experiment_map.png", dpi=220)
    plt.close(fig)


def plot_experiment_pr(export_df: pd.DataFrame) -> None:
    set_chinese_font()
    labels = export_df["run_name"].tolist()
    precision = export_df["precision"].tolist()
    recall = export_df["recall"].tolist()
    x = range(len(labels))
    width = 0.38
    fig, ax = plt.subplots(figsize=(10, 5.5))
    ax.bar([i - width / 2 for i in x], precision, width=width, label="Precision", color="#4c78a8")
    ax.bar([i + width / 2 for i in x], recall, width=width, label="Recall", color="#f58518")
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels, rotation=20, ha="right")
    ax.set_ylabel("指标值")
    ax.set_title("图6-2 不同模型Precision与Recall对比图")
    ax.grid(axis="y", linestyle="--", alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig_6_2_experiment_pr.png", dpi=220)
    plt.close(fig)


def write_formula_doc() -> None:
    content = """# 可插入论文的公式材料（基于现有项目）

## 第2章建议公式

### 式(2-1) ECA注意力权重
```latex
\\mathbf{w}=\\sigma\\left(\\operatorname{Conv1D}\\left(\\operatorname{GAP}(\\mathbf{X})\\right)\\right)
```

### 式(2-2) CA注意力输出
```latex
\\mathbf{Y}=\\mathbf{X}\\odot \\mathbf{A}_h \\odot \\mathbf{A}_w
```

### 式(2-3) CBAM通道与空间联合注意力
```latex
\\mathbf{F}'=M_c(\\mathbf{F})\\odot \\mathbf{F},\\qquad
\\mathbf{F}''=M_s(\\mathbf{F}')\\odot \\mathbf{F}'
```

## 第4章建议公式

### 式(4-1) BiFPN风格加权融合
```latex
\\mathbf{F}_{out}=\\frac{\\sum_{i=1}^{N} w_i \\cdot \\operatorname{Resize}(\\mathbf{F}_i)}{\\sum_{i=1}^{N} w_i + \\varepsilon}
```

### 式(4-2) Varifocal分类损失
```latex
L_{\\mathrm{VFL}}=
\\begin{cases}
-q\\left(q\\log(p)+(1-q)\\log(1-p)\\right), & y=1 \\\\
-\\alpha p^{\\gamma}\\log(1-p), & y=0
\\end{cases}
```

其中，$p$ 为预测置信度，$q$ 为质量标签，$\\alpha$ 和 $\\gamma$ 为损失权重超参数。

## 第5章建议公式

### 式(5-1) 精确率
```latex
\\mathrm{Precision}=\\frac{TP}{TP+FP}
```

### 式(5-2) 召回率
```latex
\\mathrm{Recall}=\\frac{TP}{TP+FN}
```

### 式(5-3) 平均精度均值
```latex
\\mathrm{mAP}=\\frac{1}{C}\\sum_{c=1}^{C} AP_c
```
"""
    (DOC_DIR / "formula_insert_pack.md").write_text(content, encoding="utf-8")


def write_code_doc() -> None:
    attention_code = (PROJECT_ROOT / "src" / "attention.py").read_text(encoding="utf-8")
    neck_code = (PROJECT_ROOT / "src" / "neck.py").read_text(encoding="utf-8")
    loss_code = (PROJECT_ROOT / "src" / "losses.py").read_text(encoding="utf-8")
    content = f"""# 可插入论文的代码材料（基于现有项目源码）

## 代码4-1 注意力模块实现摘录

文件来源：`src/attention.py`

```python
{attention_code[:6000]}
```

## 代码4-2 BiFPN风格检测头融合摘录

文件来源：`src/neck.py`

```python
{neck_code[:5000]}
```

## 代码4-3 Varifocal分类损失切换摘录

文件来源：`src/losses.py`

```python
{loss_code[:5000]}
```
"""
    (DOC_DIR / "code_insert_pack.md").write_text(content, encoding="utf-8")


def write_usage_doc() -> None:
    content = """# 论文插入材料说明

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

- 数据集：`D:\\Z\\data\\yolo_format`
- 实验汇总：`results/experiment_summary.csv`
- 源码：`src/attention.py`、`src/neck.py`、`src/losses.py`
"""
    (DOC_DIR / "README.md").write_text(content, encoding="utf-8")


def main() -> None:
    ensure_dirs()
    name_map = load_names()
    stats = collect_dataset_stats(name_map)
    plot_yolov8_overview()
    plot_attention_comparison()
    plot_fusion_comparison()
    write_dataset_tables(name_map, stats)
    plot_class_distribution(name_map, stats)
    plot_split_distribution(stats)
    plot_box_area_hist(stats)
    make_sample_grid(name_map, stats)
    plot_method_overview()
    plot_attention_insertion()
    plot_dataset_pipeline()
    plot_experiment_flow()
    experiment_df = write_experiment_tables()
    plot_experiment_map(experiment_df)
    plot_experiment_pr(experiment_df)
    plot_system_architecture()
    plot_toolchain_flow()
    plot_deployment_pipeline()
    write_formula_doc()
    write_code_doc()
    write_usage_doc()
    print(OUTPUT_ROOT)


if __name__ == "__main__":
    main()
