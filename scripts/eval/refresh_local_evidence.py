from __future__ import annotations

import argparse
import csv
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from experiment_registry import DEFAULT_COMPARE_PAIRS, VISIBLE_MODEL_ORDER


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Refresh local experiment evidence after AutoDL runs are copied back."
    )
    parser.add_argument("--project-root", type=str, default=".", help="Repository root.")
    parser.add_argument("--runs-root", type=str, default="models", help="Run directory root.")
    parser.add_argument("--summary", type=str, default="results/tables/experiment_summary.csv", help="Summary CSV path.")
    parser.add_argument("--selection", choices=("best", "last"), default="best", help="Metric row selection mode.")
    return parser.parse_args()


def run_cmd(cmd: list[str], cwd: Path) -> None:
    print("[refresh] " + " ".join(cmd))
    subprocess.run(cmd, cwd=cwd, check=True)


def load_summary(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def generate_comparisons(project_root: Path, summary_path: Path, records: list[dict[str, str]]) -> list[Path]:
    generated: list[Path] = []
    names = {record.get("run_name", "") for record in records}

    for baseline, candidate in DEFAULT_COMPARE_PAIRS:
        if baseline not in names or candidate not in names:
            print(f"[refresh] skip comparison {baseline} vs {candidate}: missing run")
            continue

        output = Path("results/comparisons") / f"compare_{baseline}_vs_{candidate}.md"
        run_cmd(
            [
                sys.executable,
                "scripts/eval/compare_runs.py",
                "--summary",
                str(summary_path),
                "--baseline",
                baseline,
                "--candidate",
                candidate,
                "--output",
                str(output),
            ],
            cwd=project_root,
        )
        generated.append(project_root / output)

    return generated


def write_status_report(
    project_root: Path,
    summary_path: Path,
    records: list[dict[str, str]],
    generated: list[Path],
) -> Path:
    report_path = project_root / "results" / "tables" / "local_evidence_status.md"
    report_path.parent.mkdir(parents=True, exist_ok=True)

    visible_like = [record for record in records if record.get("run_name", "") in VISIBLE_MODEL_ORDER]

    lines = [
        "# Local Evidence Status",
        "",
        f"- Summary: `{summary_path}`",
        f"- Run count: `{len(records)}`",
        f"- Visible run count: `{len(visible_like)}`",
        f"- Generated comparisons: `{len(generated)}`",
        "",
        "## Runs",
        "",
        "| run_name | best_epoch | mAP50 | mAP50-95 | best_pt |",
        "| --- | ---: | ---: | ---: | --- |",
    ]
    for record in records:
        lines.append(
            "| {run_name} | {best_epoch} | {mAP50} | {mAP50_95} | {best_pt} |".format(
                run_name=record.get("run_name", ""),
                best_epoch=record.get("best_epoch", ""),
                mAP50=record.get("mAP50", ""),
                mAP50_95=record.get("mAP50_95", ""),
                best_pt=record.get("best_pt", ""),
            )
        )

    lines.extend(["", "## Comparisons", ""])
    if generated:
        for path in generated:
            lines.append(f"- `{path.relative_to(project_root)}`")
    else:
        lines.append("- No comparison files were generated.")

    report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return report_path


def main() -> None:
    args = parse_args()
    project_root = Path(args.project_root).resolve()
    runs_root = Path(args.runs_root)
    summary_path = Path(args.summary)

    run_cmd(
        [
            sys.executable,
            "scripts/eval/summarize_runs.py",
            "--runs-root",
            str(runs_root),
            "--output",
            str(summary_path),
            "--selection",
            args.selection,
        ],
        cwd=project_root,
    )

    records = load_summary(project_root / summary_path)
    if not records:
        print("[refresh] summary is empty; stop.")
        return

    generated = generate_comparisons(project_root, summary_path, records)
    report_path = write_status_report(project_root, summary_path, records, generated)
    print(f"[refresh] wrote status report: {report_path}")


if __name__ == "__main__":
    main()
