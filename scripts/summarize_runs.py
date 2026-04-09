import argparse
import csv
from pathlib import Path

import yaml


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Collect YOLO run metrics into a single CSV summary.")
    parser.add_argument("--runs-root", type=str, default="runs/detect/outputs", help="Root directory containing run folders.")
    parser.add_argument("--output", type=str, default="outputs/experiment_summary.csv", help="Where to write the merged CSV.")
    return parser.parse_args()


def load_yaml_if_exists(path: Path) -> dict:
    if not path.exists():
        return {}
    return yaml.safe_load(path.read_text(encoding="utf-8")) or {}


def load_last_metrics(path: Path) -> dict:
    with path.open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    return rows[-1] if rows else {}


def stringify_attention_layers(value) -> str:
    if isinstance(value, list):
        return ",".join(str(item) for item in value)
    return str(value or "")


def collect_run_record(run_dir: Path) -> dict | None:
    results_path = run_dir / "results.csv"
    if not results_path.exists():
        return None

    metrics = load_last_metrics(results_path)
    args_data = load_yaml_if_exists(run_dir / "args.yaml")
    meta_data = load_yaml_if_exists(run_dir / "experiment_meta.yaml")
    weights_path = run_dir / "weights" / "best.pt"

    return {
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
        "precision": metrics.get("metrics/precision(B)", ""),
        "recall": metrics.get("metrics/recall(B)", ""),
        "mAP50": metrics.get("metrics/mAP50(B)", ""),
        "mAP50_95": metrics.get("metrics/mAP50-95(B)", ""),
        "train_box_loss": metrics.get("train/box_loss", ""),
        "train_cls_loss": metrics.get("train/cls_loss", ""),
        "train_dfl_loss": metrics.get("train/dfl_loss", ""),
        "val_box_loss": metrics.get("val/box_loss", ""),
        "val_cls_loss": metrics.get("val/cls_loss", ""),
        "val_dfl_loss": metrics.get("val/dfl_loss", ""),
        "time_seconds": metrics.get("time", ""),
        "notes": meta_data.get("notes", ""),
    }


def main() -> None:
    args = parse_args()
    runs_root = Path(args.runs_root)
    output_path = Path(args.output)

    records = []
    for results_path in sorted(runs_root.rglob("results.csv")):
        record = collect_run_record(results_path.parent)
        if record is not None:
            records.append(record)

    if not records:
        print(f"No results.csv files found under {runs_root.resolve()}")
        return

    output_path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = list(records[0].keys())
    with output_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)

    print(f"Wrote {len(records)} run summaries to {output_path.resolve()}")
    for record in records:
        print(
            f"- {record['run_name']}: attention={record['attention']} "
            f"mAP50={record['mAP50']} mAP50-95={record['mAP50_95']}"
        )


if __name__ == "__main__":
    main()
