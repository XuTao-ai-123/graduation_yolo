from __future__ import annotations

import csv
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
SOURCE_SUMMARY = PROJECT_ROOT / "results" / "experiment_summary.csv"
TARGET_SUMMARY = PROJECT_ROOT / "results" / "tables" / "experiment_summary.csv"
TARGET_STATUS = PROJECT_ROOT / "results" / "tables" / "local_evidence_status.md"

VISIBLE_ORDER = [
    "yolov8n_base3",
    "yolov8n_eca_neck3",
    "yolov8n_ca_neck",
    "yolov8n_cbam_neck",
    "yolov8n_cbam_neck_bifpn",
    "yolov8n_varifocal3",
    "yolov5s_baseline2",
    "yolov8s_baseline2",
]

COMPARE_FILES = [
    "results/compare_yolov8n_base3_vs_yolov8n_eca_neck3.md",
    "results/compare_yolov8n_base3_vs_yolov8n_ca_neck.md",
    "results/compare_yolov8n_base3_vs_yolov8n_cbam_neck.md",
    "results/compare_yolov8n_base3_vs_yolov8n_varifocal3.md",
    "results/compare_yolov8n_cbam_neck_vs_yolov8n_cbam_neck_bifpn.md",
    "results/compare_yolov8n_base3_vs_yolov8n_cbam_neck_bifpn.md",
    "results/compare_yolov8n_base3_vs_yolov5s_baseline2.md",
    "results/compare_yolov8n_base3_vs_yolov8s_baseline2.md",
]


def load_records() -> list[dict[str, str]]:
    with SOURCE_SUMMARY.open("r", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    by_name = {row["run_name"]: row for row in rows}
    return [by_name[name] for name in VISIBLE_ORDER if name in by_name]


def copy_visible_summary(records: list[dict[str, str]]) -> None:
    TARGET_SUMMARY.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = list(records[0].keys())
    with TARGET_SUMMARY.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)


def write_status(records: list[dict[str, str]]) -> None:
    existing_compares = [path for path in COMPARE_FILES if (PROJECT_ROOT / path).exists()]
    lines = [
        "# Local Evidence Status",
        "",
        "- Summary: `results/tables/experiment_summary.csv`",
        f"- Run count: `{len(records)}`",
        f"- Visible run count: `{len(records)}`",
        f"- Generated comparisons: `{len(existing_compares)}`",
        "",
        "## Runs",
        "",
        "| run_name | mAP50 | mAP50-95 | precision | recall | time_seconds | best_pt |",
        "| --- | ---: | ---: | ---: | ---: | ---: | --- |",
    ]
    for record in records:
        lines.append(
            "| {run_name} | {mAP50} | {mAP50_95} | {precision} | {recall} | {time_seconds} | {best_pt} |".format(
                run_name=record.get("run_name", ""),
                mAP50=record.get("mAP50", ""),
                mAP50_95=record.get("mAP50_95", ""),
                precision=record.get("precision", ""),
                recall=record.get("recall", ""),
                time_seconds=record.get("time_seconds", ""),
                best_pt=record.get("best_pt", ""),
            )
        )
    lines.extend(["", "## Comparisons", ""])
    for path in existing_compares:
        lines.append(f"- `{path}`")
    TARGET_STATUS.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    records = load_records()
    copy_visible_summary(records)
    write_status(records)
    print(TARGET_SUMMARY)
    print(TARGET_STATUS)


if __name__ == "__main__":
    main()
