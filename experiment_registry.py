from __future__ import annotations

from pathlib import Path

VISIBLE_MODEL_ORDER = (
    "yolov8n_base3",
    "yolov8n_eca_neck3",
    "yolov8n_ca_neck",
    "yolov8n_cbam_neck",
    "yolov8n_cbam_neck_bifpn",
    "yolov8n_varifocal3",
    "yolov5s_baseline2",
    "yolov8s_baseline2",
)

VISIBLE_MODEL_ROOTS = (
    "core",
    "baselines",
    "ablation",
)

VISIBLE_MODEL_PROFILES: dict[str, dict[str, str | int]] = {
    "yolov8n_base3": {
        "tier": "baseline",
        "scenario_zh": "YOLOv8n 基线模型，用作所有消融实验的参照。",
        "scenario_en": "Baseline reference for the ablation chain.",
        "rank": 10,
    },
    "yolov8n_eca_neck3": {
        "tier": "attention",
        "scenario_zh": "ECA 注意力分支，侧重轻量通道重标定。",
        "scenario_en": "ECA attention ablation.",
        "rank": 20,
    },
    "yolov8n_ca_neck": {
        "tier": "attention",
        "scenario_zh": "CA 注意力分支，用于观察坐标建模带来的变化。",
        "scenario_en": "CA attention ablation.",
        "rank": 30,
    },
    "yolov8n_cbam_neck": {
        "tier": "mainline",
        "scenario_zh": "CBAM 主线模型，当前推荐的展示版本。",
        "scenario_en": "Mainline CBAM model for presentation.",
        "rank": 40,
    },
    "yolov8n_cbam_neck_bifpn": {
        "tier": "candidate",
        "scenario_zh": "CBAM + BiFPN 结构组合，用于最终结构对比。",
        "scenario_en": "CBAM + BiFPN structural candidate.",
        "rank": 50,
    },
    "yolov8n_varifocal3": {
        "tier": "ablation",
        "scenario_zh": "Varifocal Loss 负向消融，用来说明损失替换的影响。",
        "scenario_en": "Varifocal loss ablation.",
        "rank": 60,
    },
    "yolov8s_baseline2": {
        "tier": "baseline",
        "scenario_zh": "YOLOv8s 跨系列对照基线，用于补充容量对比。",
        "scenario_en": "Cross-family YOLOv8s baseline.",
        "rank": 90,
    },
    "yolov5s_baseline2": {
        "tier": "baseline",
        "scenario_zh": "YOLOv5s 跨系列对照基线，用于补充老版本对比。",
        "scenario_en": "Cross-family YOLOv5s baseline.",
        "rank": 91,
    },
}

VISIBLE_MODEL_ROOT_BY_NAME: dict[str, str] = {
    "yolov8n_base3": "core",
    "yolov8n_eca_neck3": "core",
    "yolov8n_ca_neck": "core",
    "yolov8n_cbam_neck": "core",
    "yolov8n_cbam_neck_bifpn": "core",
    "yolov8n_varifocal3": "ablation",
    "yolov5s_baseline2": "baselines",
    "yolov8s_baseline2": "baselines",
}

DEFAULT_COMPARE_PAIRS = (
    ("yolov8n_base3", "yolov8n_eca_neck3"),
    ("yolov8n_base3", "yolov8n_ca_neck"),
    ("yolov8n_base3", "yolov8n_cbam_neck"),
    ("yolov8n_base3", "yolov8n_varifocal3"),
    ("yolov8n_cbam_neck", "yolov8n_cbam_neck_bifpn"),
    ("yolov8n_base3", "yolov8n_cbam_neck_bifpn"),
    ("yolov8n_base3", "yolov5s_baseline2"),
    ("yolov8n_base3", "yolov8s_baseline2"),
)

DEFAULT_FETCH_RUNS = VISIBLE_MODEL_ORDER
DEFAULT_DEMO_RUNS = VISIBLE_MODEL_ORDER


def visible_run_root(run_name: str) -> str | None:
    return VISIBLE_MODEL_ROOT_BY_NAME.get(run_name)


def visible_run_dir(runs_root: Path, run_name: str) -> Path | None:
    root_name = visible_run_root(run_name)
    if root_name is None:
        return None
    candidate = runs_root / root_name / run_name
    return candidate if candidate.exists() else None


def iter_visible_run_dirs(runs_root: Path) -> list[Path]:
    found: list[Path] = []
    for run_name in VISIBLE_MODEL_ORDER:
        run_dir = visible_run_dir(runs_root, run_name)
        if run_dir is not None:
            found.append(run_dir)
    return found
