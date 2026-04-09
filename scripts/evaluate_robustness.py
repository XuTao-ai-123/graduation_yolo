import argparse
import csv
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
for candidate in (PROJECT_ROOT, SRC_ROOT):
    candidate_str = str(candidate)
    if candidate_str not in sys.path:
        sys.path.insert(0, candidate_str)

from runtime import configure_runtime

configure_runtime()

from attention import ATTENTION_CHOICES, apply_attention_variant
from dataset_cache import ensure_dataset_cache
from neck import NECK_FUSION_CHOICES, apply_neck_variant
from ultralytics import YOLO


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run grouped robustness evaluation from a generated manifest CSV.")
    parser.add_argument("--weights", type=str, required=True, help="Path to model weights.")
    parser.add_argument("--manifest", type=str, required=True, help="Path to robustness_groups.csv.")
    parser.add_argument("--imgsz", type=int, default=640)
    parser.add_argument("--batch", type=int, default=16)
    parser.add_argument("--device", type=str, default="0", help="'0' for GPU 0; 'cpu' for CPU.")
    parser.add_argument("--split", type=str, default="test", help="Dataset split name to evaluate from each generated yaml.")
    parser.add_argument("--groups", type=str, default="", help="Optional comma-separated group_name filter.")
    parser.add_argument("--model_label", type=str, default="", help="Short label written into the summary outputs.")
    parser.add_argument("--attention", type=str, default="none", choices=ATTENTION_CHOICES, help="Optionally inject attention into a plain base model/checkpoint.")
    parser.add_argument("--attention_layers", type=str, default="", help="Optional comma-separated layer indices to override the attention preset.")
    parser.add_argument("--neck_fusion", type=str, default="none", choices=NECK_FUSION_CHOICES, help="Optionally inject a neck/head fusion variant into a plain base model/checkpoint.")
    parser.add_argument("--project", type=str, default="outputs/robustness_runs", help="Where per-group Ultralytics val outputs should be stored.")
    parser.add_argument("--name", type=str, default="", help="Optional prefix for per-group run directories.")
    parser.add_argument("--output", type=str, default="", help="CSV path for merged robustness metrics.")
    parser.add_argument("--markdown_output", type=str, default="", help="Markdown path for a compact robustness table.")
    return parser.parse_args()


def load_manifest(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def as_float(value) -> float | str:
    if value in ("", None):
        return ""
    return float(value)


def format_metric(value) -> str:
    if value in ("", None):
        return ""
    return f"{float(value):.6f}"


def build_markdown(rows: list[dict], model_label: str, weights_path: Path) -> str:
    lines = [
        "# Robustness Evaluation",
        "",
        f"- model_label: `{model_label}`",
        f"- weights: `{weights_path.resolve()}`",
        "",
        "| category | group_name | images | boxes | precision | recall | mAP50 | mAP50-95 |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for row in rows:
        lines.append(
            f"| {row['category']} | {row['group_name']} | {row['image_count']} | {row['box_count']} | "
            f"{row['precision']} | {row['recall']} | {row['mAP50']} | {row['mAP50_95']} |"
        )
    return "\n".join(lines) + "\n"


def main() -> None:
    args = parse_args()
    manifest_path = Path(args.manifest).resolve()
    weights_path = Path(args.weights).resolve()
    rows = load_manifest(manifest_path)
    selected_groups = {item.strip() for item in args.groups.split(",") if item.strip()}
    if selected_groups:
        rows = [row for row in rows if row["group_name"] in selected_groups]
    rows = [row for row in rows if int(float(row.get("image_count") or 0)) > 0]
    if not rows:
        raise SystemExit("No robustness groups selected for evaluation.")

    model_label = args.model_label or weights_path.stem
    run_prefix = args.name or model_label
    output_path = Path(args.output).resolve() if args.output else manifest_path.parent / f"{model_label}_robustness.csv"
    markdown_path = (
        Path(args.markdown_output).resolve()
        if args.markdown_output
        else manifest_path.parent / f"{model_label}_robustness.md"
    )

    model = YOLO(str(weights_path))
    apply_attention_variant(model, variant=args.attention, layers_spec=args.attention_layers)
    apply_neck_variant(model, variant=args.neck_fusion)

    summary_rows = []
    for row in rows:
        group_yaml = Path(row["group_yaml"]).resolve()
        ensure_dataset_cache(str(group_yaml))
        save_name = f"{run_prefix}_{row['group_name']}"
        metrics = model.val(
            data=str(group_yaml),
            imgsz=args.imgsz,
            batch=args.batch,
            device=args.device,
            split=args.split,
            project=args.project,
            name=save_name,
            exist_ok=True,
        )
        box = metrics.box
        speed = metrics.speed or {}
        summary_rows.append(
            {
                "model_label": model_label,
                "weights": str(weights_path),
                "category": row["category"],
                "group_name": row["group_name"],
                "display_name": row["display_name"],
                "paper_label": row.get("paper_label", ""),
                "source": row.get("source", ""),
                "image_count": row["image_count"],
                "box_count": row["box_count"],
                "precision": format_metric(box.mp),
                "recall": format_metric(box.mr),
                "mAP50": format_metric(box.map50),
                "mAP50_95": format_metric(box.map),
                "preprocess_ms": format_metric(speed.get("preprocess")),
                "inference_ms": format_metric(speed.get("inference")),
                "postprocess_ms": format_metric(speed.get("postprocess")),
                "group_yaml": str(group_yaml),
                "save_dir": str(Path(metrics.save_dir).resolve()),
                "notes": row.get("notes", ""),
            }
        )
        print(
            f"[robustness] {row['group_name']}: "
            f"mAP50={summary_rows[-1]['mAP50']} mAP50-95={summary_rows[-1]['mAP50_95']}"
        )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = list(summary_rows[0].keys())
    with output_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(summary_rows)

    markdown_path.parent.mkdir(parents=True, exist_ok=True)
    markdown_path.write_text(build_markdown(summary_rows, model_label, weights_path), encoding="utf-8")

    print(f"Wrote robustness summary to {output_path}")
    print(f"Wrote robustness markdown to {markdown_path}")


if __name__ == "__main__":
    main()
