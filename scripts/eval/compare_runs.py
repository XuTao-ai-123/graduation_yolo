import argparse
import csv
from pathlib import Path


METRIC_FIELDS = ("mAP50", "mAP50_95", "precision", "recall", "time_seconds")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Compare two experiment runs from experiment_summary.csv.")
    parser.add_argument("--summary", type=str, default="results/tables/experiment_summary.csv", help="Path to the merged experiment summary CSV.")
    parser.add_argument("--baseline", type=str, required=True, help="Baseline run_name.")
    parser.add_argument("--candidate", type=str, required=True, help="Candidate run_name.")
    parser.add_argument("--output", type=str, default="results/comparisons/run_comparison.md", help="Markdown output path.")
    return parser.parse_args()


def load_records(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def find_record(records: list[dict], run_name: str) -> dict:
    for record in records:
        if record["run_name"] == run_name:
            return record
    raise ValueError(f"Run '{run_name}' not found in summary.")


def as_float(value: str) -> float | None:
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def format_delta(base: str, cand: str) -> str:
    base_value = as_float(base)
    cand_value = as_float(cand)
    if base_value is None or cand_value is None:
        return "-"
    delta = cand_value - base_value
    return f"{delta:+.6f}"


def build_markdown(baseline: dict, candidate: dict) -> str:
    lines = [
        "# Run Comparison",
        "",
        f"- Baseline: `{baseline['run_name']}`",
        f"- Candidate: `{candidate['run_name']}`",
        "",
        "## Setup",
        "",
        "| Field | Baseline | Candidate |",
        "| --- | --- | --- |",
        f"| model_init | {baseline['model_init']} | {candidate['model_init']} |",
        f"| attention | {baseline['attention']} | {candidate['attention']} |",
        f"| neck_fusion | {baseline.get('neck_fusion', '')} | {candidate.get('neck_fusion', '')} |",
        f"| cls_loss | {baseline.get('cls_loss', 'bce')} | {candidate.get('cls_loss', 'bce')} |",
        f"| attention_layers | {baseline['attention_layers']} | {candidate['attention_layers']} |",
        f"| imgsz | {baseline['imgsz']} | {candidate['imgsz']} |",
        f"| batch | {baseline['batch']} | {candidate['batch']} |",
        f"| epochs | {baseline['epochs']} | {candidate['epochs']} |",
        f"| optimizer | {baseline['optimizer']} | {candidate['optimizer']} |",
        f"| device | {baseline['device']} | {candidate['device']} |",
        "",
        "## Metrics",
        "",
        "| Metric | Baseline | Candidate | Delta |",
        "| --- | --- | --- | --- |",
    ]
    for field in METRIC_FIELDS:
        lines.append(
            f"| {field} | {baseline.get(field, '')} | {candidate.get(field, '')} | "
            f"{format_delta(baseline.get(field, ''), candidate.get(field, ''))} |"
        )
    lines.extend(
        [
            "",
            "## Notes",
            "",
            f"- Baseline notes: {baseline.get('notes', '')}",
            f"- Candidate notes: {candidate.get('notes', '')}",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> None:
    args = parse_args()
    records = load_records(Path(args.summary))
    baseline = find_record(records, args.baseline)
    candidate = find_record(records, args.candidate)
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(build_markdown(baseline, candidate), encoding="utf-8")
    print(f"Wrote comparison to {output_path.resolve()}")


if __name__ == "__main__":
    main()
