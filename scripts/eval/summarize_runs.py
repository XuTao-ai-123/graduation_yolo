from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path
from typing import Any

import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from experiment_registry import VISIBLE_MODEL_ORDER, visible_run_root


METRIC_COLUMN_MAP = {
    "precision": "metrics/precision(B)",
    "recall": "metrics/recall(B)",
    "mAP50": "metrics/mAP50(B)",
    "mAP50_95": "metrics/mAP50-95(B)",
    "train_box_loss": "train/box_loss",
    "train_cls_loss": "train/cls_loss",
    "train_dfl_loss": "train/dfl_loss",
    "val_box_loss": "val/box_loss",
    "val_cls_loss": "val/cls_loss",
    "val_dfl_loss": "val/dfl_loss",
    "time_seconds": "time",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Collect YOLO run metrics into a single CSV summary.")
    parser.add_argument("--runs-root", type=str, default="models", help="Root directory containing run folders.")
    parser.add_argument("--output", type=str, default="results/tables/experiment_summary.csv", help="Where to write the merged CSV.")
    parser.add_argument(
        "--selection",
        type=str,
        default="best",
        choices=("best", "last"),
        help="How to select the exported metrics row from results.csv.",
    )
    parser.add_argument(
        "--include-hidden",
        action="store_true",
        help="Also include non-canonical run folders such as legacy auxiliary runs or historical test runs.",
    )
    return parser.parse_args()


def load_yaml_if_exists(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    return yaml.safe_load(path.read_text(encoding="utf-8")) or {}


def load_results_rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def as_float(value: Any) -> float | None:
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def stringify_attention_layers(value: Any) -> str:
    if isinstance(value, list):
        return ",".join(str(item) for item in value)
    return str(value or "")


def row_metric_value(row: dict[str, str], key: str) -> str:
    column = METRIC_COLUMN_MAP[key]
    return row.get(column, "")


def is_visible_run_dir(run_dir: Path) -> bool:
    run_name = run_dir.name
    expected_root = visible_run_root(run_name)
    if expected_root is None:
        return False
    return expected_root in run_dir.parts


def select_metric_rows(
    rows: list[dict[str, str]],
    selection: str,
) -> tuple[dict[str, str], dict[str, str], str]:
    if not rows:
        return {}, {}, "missing_results_csv"

    last_row = rows[-1]
    if selection == "last":
        return last_row, last_row, "last_row"

    indexed_rows: list[tuple[float, int, dict[str, str]]] = []
    for row in rows:
        map95 = as_float(row.get("metrics/mAP50-95(B)", ""))
        epoch = int(as_float(row.get("epoch", "")) or -1)
        if map95 is None:
            continue
        indexed_rows.append((map95, epoch, row))

    if not indexed_rows:
        return last_row, last_row, "last_row_fallback"

    # Match Ultralytics best.pt selection as closely as possible:
    # best fitness == max mAP50-95, and ties are overwritten by later epochs.
    indexed_rows.sort(key=lambda item: (item[0], item[1]))
    best_row = indexed_rows[-1][2]
    return best_row, last_row, "best_epoch_by_map50_95"


def collect_run_record(run_dir: Path, selection: str = "best") -> dict[str, Any] | None:
    results_path = run_dir / "results.csv"
    if not results_path.exists():
        return None

    rows = load_results_rows(results_path)
    metrics, last_metrics, selection_note = select_metric_rows(rows, selection)
    args_data = load_yaml_if_exists(run_dir / "args.yaml")
    meta_data = load_yaml_if_exists(run_dir / "experiment_meta.yaml")
    weights_path = run_dir / "weights" / "best.pt"

    record: dict[str, Any] = {
        "run_name": run_dir.name,
        "run_dir": str(run_dir.resolve()),
        "best_pt": str(weights_path.resolve()) if weights_path.exists() else "",
        "model_init": meta_data.get("model_init", ""),
        "attention": meta_data.get("attention", "none"),
        "attention_layers": stringify_attention_layers(meta_data.get("attention_layers", [])),
        "neck_fusion": meta_data.get("neck_fusion", "none"),
        "cls_loss": meta_data.get("cls_loss", "bce"),
        "vfl_gamma": meta_data.get("vfl_gamma", ""),
        "vfl_alpha": meta_data.get("vfl_alpha", ""),
        "imgsz": meta_data.get("imgsz", args_data.get("imgsz", "")),
        "batch": meta_data.get("batch", args_data.get("batch", "")),
        "epochs": meta_data.get("epochs", args_data.get("epochs", "")),
        "optimizer": meta_data.get("optimizer", args_data.get("optimizer", "")),
        "lr0": meta_data.get("lr0", args_data.get("lr0", "")),
        "device": meta_data.get("device", args_data.get("device", "")),
        "fraction": meta_data.get("fraction", args_data.get("fraction", "")),
        "selection_mode": selection_note,
        "best_epoch": metrics.get("epoch", ""),
        "last_epoch": last_metrics.get("epoch", ""),
        "results_rows": len(rows),
        "notes": meta_data.get("notes", ""),
    }

    for key in METRIC_COLUMN_MAP:
        record[key] = row_metric_value(metrics, key)
        record[f"last_{key}"] = row_metric_value(last_metrics, key)

    return record


def collect_records(runs_root: Path, selection: str = "best") -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for results_path in sorted(runs_root.rglob("results.csv")):
        run_dir = results_path.parent
        if not is_visible_run_dir(run_dir):
            continue
        record = collect_run_record(run_dir, selection=selection)
        if record is not None:
            records.append(record)
    order_index = {name: idx for idx, name in enumerate(VISIBLE_MODEL_ORDER)}
    records.sort(key=lambda item: (order_index.get(item["run_name"], len(order_index)), item["run_name"]))
    return records


def write_records(records: list[dict[str, Any]], output_path: Path) -> None:
    if not records:
        raise ValueError("No records to write.")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = list(records[0].keys())
    with output_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)


def main() -> None:
    args = parse_args()
    runs_root = Path(args.runs_root)
    output_path = Path(args.output)

    if args.include_hidden:
        records = []
        for results_path in sorted(runs_root.rglob("results.csv")):
            record = collect_run_record(results_path.parent, selection=args.selection)
            if record is not None:
                records.append(record)
        records.sort(key=lambda item: item["run_name"])
    else:
        records = collect_records(runs_root, selection=args.selection)
    if not records:
        print(f"No results.csv files found under {runs_root.resolve()}")
        return

    write_records(records, output_path)

    print(
        f"Wrote {len(records)} run summaries to {output_path.resolve()} "
        f"(selection={args.selection})"
    )
    for record in records:
        print(
            f"- {record['run_name']}: "
            f"best_epoch={record['best_epoch']} "
            f"mAP50={record['mAP50']} "
            f"mAP50-95={record['mAP50_95']}"
        )


if __name__ == "__main__":
    main()
