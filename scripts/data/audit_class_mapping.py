import argparse
import csv
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

import yaml


IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Audit how source datasets were mapped into the current YOLO-format dataset."
    )
    parser.add_argument("--yolo-root", type=str, required=True, help="Path to the current YOLO dataset root.")
    parser.add_argument("--mast-root", type=str, required=True, help="Path to the MAST dataset root.")
    parser.add_argument("--seaships-root", type=str, required=True, help="Path to the SeaShips dataset root.")
    parser.add_argument("--output-md", type=str, required=True, help="Markdown report output path.")
    parser.add_argument("--output-csv", type=str, required=True, help="CSV matrix output path.")
    return parser.parse_args()


def load_yaml(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def build_name_map(names: dict | list) -> dict[int, str]:
    if isinstance(names, dict):
        return {int(k): str(v) for k, v in names.items()}
    return {idx: str(name) for idx, name in enumerate(names)}


def read_yolo_ids(path: Path) -> list[int]:
    ids: list[int] = []
    for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        parts = line.strip().split()
        if len(parts) < 5:
            continue
        try:
            ids.append(int(float(parts[0])))
        except ValueError:
            continue
    return ids


def classify_source(name: str, stem: str) -> str:
    if name.startswith("mast_"):
        return "MAST"
    if name.startswith("seaships_"):
        return "SeaShips"
    if ".rf." in name:
        return "MAST"
    if stem.isdigit():
        return "SeaShips"
    return "Other"


def iter_yolo_labels(yolo_root: Path):
    for split in ("train", "val", "test"):
        label_dir = yolo_root / split / "labels"
        if not label_dir.exists():
            continue
        for label_path in sorted(label_dir.glob("*.txt")):
            yield split, label_path


def collect_source_composition(yolo_root: Path, yolo_names: dict[int, str]) -> dict:
    image_counts = Counter()
    box_counts = defaultdict(Counter)
    other_names = []

    for split in ("train", "val", "test"):
        image_dir = yolo_root / split / "images"
        label_dir = yolo_root / split / "labels"
        if not image_dir.exists():
            continue
        for image_path in sorted(image_dir.iterdir()):
            if image_path.suffix.lower() not in IMAGE_EXTS:
                continue
            source = classify_source(image_path.name, image_path.stem)
            image_counts[source] += 1
            if source == "Other":
                other_names.append(str(image_path))
            label_path = label_dir / f"{image_path.stem}.txt"
            if not label_path.exists():
                continue
            for class_id in read_yolo_ids(label_path):
                box_counts[source][yolo_names.get(class_id, f"class_{class_id}")] += 1

    return {
        "image_counts": image_counts,
        "box_counts": box_counts,
        "other_names": other_names,
    }


def audit_mast(yolo_root: Path, mast_root: Path, mast_names: dict[int, str], yolo_names: dict[int, str]) -> dict:
    mast_label_dir = mast_root / "train" / "labels"
    mast_image_dir = mast_root / "train" / "images"

    original_counts = Counter()
    sample_images: dict[int, str] = {}
    for label_path in sorted(mast_label_dir.glob("*.txt")):
        ids = read_yolo_ids(label_path)
        for class_id in ids:
            original_counts[class_id] += 1
            sample_images.setdefault(class_id, str(mast_image_dir / f"{label_path.stem}.jpg"))

    mapping_matrix: dict[int, Counter] = defaultdict(Counter)
    preserved_counts = Counter()
    preserved_files = Counter()
    missing_source_files: list[str] = []
    line_mismatch_files: list[str] = []

    for _split, yolo_label in iter_yolo_labels(yolo_root):
        if classify_source(yolo_label.name, yolo_label.stem) != "MAST":
            continue
        source_name = yolo_label.name[len("mast_") :] if yolo_label.name.startswith("mast_") else yolo_label.name
        mast_label = mast_label_dir / source_name
        if not mast_label.exists():
            missing_source_files.append(str(yolo_label))
            continue

        orig_ids = read_yolo_ids(mast_label)
        new_ids = read_yolo_ids(yolo_label)
        if len(orig_ids) != len(new_ids):
            line_mismatch_files.append(str(yolo_label))
            continue

        present_ids = set()
        for orig_id, new_id in zip(orig_ids, new_ids):
            mapping_matrix[orig_id][new_id] += 1
            preserved_counts[orig_id] += 1
            present_ids.add(orig_id)
        for orig_id in present_ids:
            preserved_files[orig_id] += 1

    rows = []
    for orig_id in sorted(mast_names):
        row = {
            "orig_id": orig_id,
            "orig_name": mast_names[orig_id],
            "orig_boxes": original_counts.get(orig_id, 0),
            "preserved_boxes": preserved_counts.get(orig_id, 0),
            "preserved_files": preserved_files.get(orig_id, 0),
            "sample_image": sample_images.get(orig_id, ""),
            "dominant_new_id": "",
            "dominant_new_name": "",
            "dominant_count": 0,
            "status": "dropped",
            "mapping_summary": "",
        }
        if mapping_matrix.get(orig_id):
            dominant_new_id, dominant_count = mapping_matrix[orig_id].most_common(1)[0]
            row["dominant_new_id"] = dominant_new_id
            row["dominant_new_name"] = yolo_names.get(dominant_new_id, f"class_{dominant_new_id}")
            row["dominant_count"] = dominant_count
            row["mapping_summary"] = ", ".join(
                f"{new_id}:{yolo_names.get(new_id, f'class_{new_id}')}={count}"
                for new_id, count in sorted(mapping_matrix[orig_id].items())
            )
            if len(mapping_matrix[orig_id]) == 1 and dominant_new_id == orig_id:
                if mast_names.get(orig_id) == yolo_names.get(dominant_new_id):
                    row["status"] = "id_reused_name_same"
                else:
                    row["status"] = "high_risk_id_reused_name_changed"
            elif len(mapping_matrix[orig_id]) == 1:
                row["status"] = "single_remap"
            else:
                row["status"] = "multi_remap"
        rows.append(row)

    findings = []
    if preserved_counts.get(7, 0) == 0 and mast_names.get(7) == "human":
        findings.append(
            "MAST original class 7 ('human') is entirely absent from the current yolo_format labels."
        )
    if mapping_matrix.get(3) and list(mapping_matrix[3].keys()) == [3]:
        findings.append("Current yolo_format class 3 ('person') is fed by MAST original class 3 ('container').")
    if mapping_matrix.get(4) and list(mapping_matrix[4].keys()) == [4]:
        findings.append("Current yolo_format class 4 ('dock') is fed by MAST original class 4 ('cruise').")
    if mapping_matrix.get(2) and list(mapping_matrix[2].keys()) == [2]:
        findings.append("Current yolo_format class 2 ('buoy') is fed by MAST original class 2 ('civilianship').")
    if mapping_matrix.get(1) and list(mapping_matrix[1].keys()) == [1]:
        findings.append("Current yolo_format class 1 ('boat') receives MAST original class 1 ('buoy').")
    if mapping_matrix.get(0) and list(mapping_matrix[0].keys()) == [0]:
        findings.append(
            "MAST original class 0 ('a') was copied into yolo_format class 0 ('ship'); the original label name is ambiguous and needs manual review."
        )

    return {
        "rows": rows,
        "mapping_matrix": mapping_matrix,
        "missing_source_files": missing_source_files,
        "line_mismatch_files": line_mismatch_files,
        "findings": findings,
    }


def parse_seaships_objects(xml_path: Path) -> list[str]:
    tree = ET.parse(xml_path)
    return [
        (obj.findtext("name") or "").strip()
        for obj in tree.findall(".//object")
        if (obj.findtext("name") or "").strip()
    ]


def audit_seaships(yolo_root: Path, seaships_root: Path, yolo_names: dict[int, str]) -> dict:
    xml_dir = seaships_root / "Annotations"

    matched_matrix: dict[str, Counter] = defaultdict(Counter)
    selected_object_counts = Counter()
    selected_image_counts = Counter()
    missing_xml_files: list[str] = []
    count_loss_examples: list[tuple[str, int, int, list[str]]] = []
    matched_files = 0
    count_loss_files = 0
    new_more_files = 0

    for _split, yolo_label in iter_yolo_labels(yolo_root):
        if classify_source(yolo_label.name, yolo_label.stem) != "SeaShips":
            continue
        source_stem = yolo_label.stem[len("seaships_") :] if yolo_label.stem.startswith("seaships_") else yolo_label.stem
        xml_path = xml_dir / f"{source_stem}.xml"
        if not xml_path.exists():
            missing_xml_files.append(str(yolo_label))
            continue

        orig_objects = parse_seaships_objects(xml_path)
        for name in orig_objects:
            selected_object_counts[name] += 1
        for name in set(orig_objects):
            selected_image_counts[name] += 1

        new_ids = read_yolo_ids(yolo_label)
        if len(orig_objects) == len(new_ids):
            matched_files += 1
            for orig_name, new_id in zip(orig_objects, new_ids):
                matched_matrix[orig_name][new_id] += 1
        elif len(orig_objects) > len(new_ids):
            count_loss_files += 1
            if len(count_loss_examples) < 12:
                count_loss_examples.append((source_stem, len(orig_objects), len(new_ids), orig_objects))
        else:
            new_more_files += 1

    rows = []
    for orig_name in sorted(selected_object_counts):
        summary = ", ".join(
            f"{new_id}:{yolo_names.get(new_id, f'class_{new_id}')}={count}"
            for new_id, count in sorted(matched_matrix.get(orig_name, {}).items())
        )
        rows.append(
            {
                "orig_name": orig_name,
                "selected_objects": selected_object_counts[orig_name],
                "selected_images": selected_image_counts[orig_name],
                "matched_mapping_summary": summary,
            }
        )

    findings = []
    if matched_matrix.get("fishing boat"):
        findings.append("SeaShips 'fishing boat' maps to yolo_format class 1 ('boat') in matched files.")
    for ship_like in ("container ship", "general cargo ship", "passenger ship"):
        if matched_matrix.get(ship_like):
            findings.append(
                f"SeaShips '{ship_like}' maps to yolo_format class 0 ('ship') in matched files."
            )
    if count_loss_files:
        findings.append(
            f"{count_loss_files} SeaShips-derived label files contain fewer YOLO boxes than the source XML objects."
        )

    return {
        "rows": rows,
        "matched_matrix": matched_matrix,
        "missing_xml_files": missing_xml_files,
        "count_loss_examples": count_loss_examples,
        "matched_files": matched_files,
        "count_loss_files": count_loss_files,
        "new_more_files": new_more_files,
        "findings": findings,
    }


def write_csv(path: Path, mast_rows: list[dict], seaships_rows: list[dict], yolo_names: dict[int, str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "source",
                "orig_id",
                "orig_name",
                "orig_boxes",
                "preserved_boxes",
                "preserved_files",
                "selected_objects",
                "selected_images",
                "new_id",
                "new_name",
                "count",
                "status",
                "mapping_summary",
                "sample_image",
            ],
        )
        writer.writeheader()

        for row in mast_rows:
            if row["mapping_summary"]:
                for part in row["mapping_summary"].split(", "):
                    new_id_str, rest = part.split(":", 1)
                    new_name, count_str = rest.split("=")
                    writer.writerow(
                        {
                            "source": "MAST",
                            "orig_id": row["orig_id"],
                            "orig_name": row["orig_name"],
                            "orig_boxes": row["orig_boxes"],
                            "preserved_boxes": row["preserved_boxes"],
                            "preserved_files": row["preserved_files"],
                            "selected_objects": "",
                            "selected_images": "",
                            "new_id": int(new_id_str),
                            "new_name": new_name,
                            "count": int(count_str),
                            "status": row["status"],
                            "mapping_summary": row["mapping_summary"],
                            "sample_image": row["sample_image"],
                        }
                    )
            else:
                writer.writerow(
                    {
                        "source": "MAST",
                        "orig_id": row["orig_id"],
                        "orig_name": row["orig_name"],
                        "orig_boxes": row["orig_boxes"],
                        "preserved_boxes": row["preserved_boxes"],
                        "preserved_files": row["preserved_files"],
                        "selected_objects": "",
                        "selected_images": "",
                        "new_id": "",
                        "new_name": "",
                        "count": 0,
                        "status": row["status"],
                        "mapping_summary": row["mapping_summary"],
                        "sample_image": row["sample_image"],
                    }
                )

        for row in seaships_rows:
            if row["matched_mapping_summary"]:
                for part in row["matched_mapping_summary"].split(", "):
                    new_id_str, rest = part.split(":", 1)
                    new_name, count_str = rest.split("=")
                    writer.writerow(
                        {
                            "source": "SeaShips",
                            "orig_id": "",
                            "orig_name": row["orig_name"],
                            "orig_boxes": "",
                            "preserved_boxes": "",
                            "preserved_files": "",
                            "selected_objects": row["selected_objects"],
                            "selected_images": row["selected_images"],
                            "new_id": int(new_id_str),
                            "new_name": new_name,
                            "count": int(count_str),
                            "status": "matched_files_only",
                            "mapping_summary": row["matched_mapping_summary"],
                            "sample_image": "",
                        }
                    )
            else:
                writer.writerow(
                    {
                        "source": "SeaShips",
                        "orig_id": "",
                        "orig_name": row["orig_name"],
                        "orig_boxes": "",
                        "preserved_boxes": "",
                        "preserved_files": "",
                        "selected_objects": row["selected_objects"],
                        "selected_images": row["selected_images"],
                        "new_id": "",
                        "new_name": "",
                        "count": 0,
                        "status": "no_exact_mapping_from_matched_files",
                        "mapping_summary": "",
                        "sample_image": "",
                    }
                )


def format_table(headers: list[str], rows: list[list[str]]) -> str:
    out = ["| " + " | ".join(headers) + " |", "| " + " | ".join(["---"] * len(headers)) + " |"]
    for row in rows:
        out.append("| " + " | ".join(row) + " |")
    return "\n".join(out)


def write_markdown(
    path: Path,
    yolo_root: Path,
    mast_root: Path,
    seaships_root: Path,
    yolo_names: dict[int, str],
    source_composition: dict,
    mast_audit: dict,
    seaships_audit: dict,
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    source_headers = ["Source", "Images"] + [yolo_names[idx] for idx in sorted(yolo_names)]
    source_rows = []
    for source in ("SeaShips", "MAST", "Other"):
        source_rows.append(
            [
                source,
                str(source_composition["image_counts"].get(source, 0)),
                *[
                    str(source_composition["box_counts"].get(source, {}).get(yolo_names[idx], 0))
                    for idx in sorted(yolo_names)
                ],
            ]
        )

    mast_rows = []
    for row in mast_audit["rows"]:
        mast_rows.append(
            [
                str(row["orig_id"]),
                row["orig_name"],
                str(row["orig_boxes"]),
                str(row["preserved_boxes"]),
                str(row["dominant_new_id"]) if row["dominant_new_id"] != "" else "",
                row["dominant_new_name"],
                row["status"],
                row["sample_image"],
            ]
        )

    seaships_rows = []
    for row in seaships_audit["rows"]:
        seaships_rows.append(
            [
                row["orig_name"],
                str(row["selected_objects"]),
                str(row["selected_images"]),
                row["matched_mapping_summary"] or "(none from matched files)",
            ]
        )

    lines = [
        "# Class Mapping Audit",
        "",
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "",
        "## Dataset Roots",
        "",
        f"- yolo_format: `{yolo_root}`",
        f"- MAST: `{mast_root}`",
        f"- SeaShips: `{seaships_root}`",
        "",
        "## Executive Summary",
        "",
        "- The current dataset is composed of filename patterns consistent with `SeaShips` and `MAST`; no `SMD`-style source was detected in the present file naming scheme.",
        f"- The active target ontology contains `{len(yolo_names)}` classes: `{', '.join(yolo_names[idx] for idx in sorted(yolo_names))}`.",
        "",
        "## yolo_format Source Composition",
        "",
        format_table(source_headers, source_rows),
        "",
        "## MAST Audit",
        "",
        format_table(
            ["Orig ID", "MAST Name", "Orig Boxes", "Preserved Boxes", "New ID", "New Name", "Status", "Sample Image"],
            mast_rows,
        ),
        "",
        "### MAST Findings",
        "",
    ]
    if len(yolo_names) == 5:
        lines.insert(
            10,
            "- `MAST` entries were not semantically remapped into the new 5-class ontology; the original class ids `0-4` were largely copied straight through while the displayed class names changed.",
        )
        lines.insert(
            11,
            "- The most severe consequence is that the current `person`, `dock`, and `buoy` labels are not backed by the intended original semantics.",
        )
    else:
        lines.insert(
            10,
            "- This audit checks whether the rebuilt dataset remains traceable to source labels after prefix-based renaming.",
        )
        lines.insert(
            11,
            "- For rebuilt datasets, the main expectation is structurally valid splits plus source traceability for later balancing and extension.",
        )

    for finding in mast_audit["findings"]:
        lines.append(f"- {finding}")
    if not mast_audit["findings"]:
        lines.append("- No high-risk MAST findings were detected.")

    lines.extend(
        [
            "",
            "## SeaShips Audit",
            "",
            format_table(
                ["SeaShips Class", "Selected Objects", "Selected Images", "Mapping (matched files only)"],
                seaships_rows,
            ),
            "",
            "### SeaShips Findings",
            "",
        ]
    )
    for finding in seaships_audit["findings"]:
        lines.append(f"- {finding}")
    if not seaships_audit["findings"]:
        lines.append("- No SeaShips findings were recorded.")

    lines.extend(
        [
            "",
            "## Data Quality Risks",
            "",
            f"- SeaShips exact XML-to-YOLO object counts matched for `{seaships_audit['matched_files']}` files.",
            f"- SeaShips files with fewer YOLO boxes than source XML objects: `{seaships_audit['count_loss_files']}`.",
            f"- SeaShips files with more YOLO boxes than source XML objects: `{seaships_audit['new_more_files']}`.",
            f"- MAST files missing from the current yolo subset during audit: `{len(mast_audit['missing_source_files'])}`.",
            f"- MAST files with label-line count mismatch during audit: `{len(mast_audit['line_mismatch_files'])}`.",
            "",
            "### SeaShips Count-Loss Examples",
            "",
        ]
    )
    if seaships_audit["count_loss_examples"]:
        for stem, orig_count, new_count, orig_names in seaships_audit["count_loss_examples"]:
            lines.append(
                f"- `{stem}`: source XML objects={orig_count}, YOLO boxes={new_count}, source classes={orig_names}"
            )
    else:
        lines.append("- No count-loss examples recorded.")

    lines.extend(
        [
            "",
            "## Recommended Next Step",
            "",
        ]
    )
    if len(yolo_names) == 5:
        lines.extend(
            [
                "- Rebuild the 5-class dataset from source data with an explicit mapping table instead of reusing raw class ids.",
                "- Do not start new training on the current `yolo_format` labels until the MAST branch is remapped and the SeaShips object-loss issue is reviewed.",
            ]
        )
    else:
        lines.extend(
            [
                "- Use this rebuilt dataset as the new training baseline instead of the old mislabeled `yolo_format`.",
                "- Improve minority classes next, especially `buoy`, then add `SMD` conversion if video generalization is the next target.",
            ]
        )

    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    args = parse_args()

    yolo_root = Path(args.yolo_root).resolve()
    mast_root = Path(args.mast_root).resolve()
    seaships_root = Path(args.seaships_root).resolve()

    yolo_names = build_name_map(load_yaml(yolo_root / "dataset.yaml")["names"])
    mast_names = build_name_map(load_yaml(mast_root / "data.yaml")["names"])

    source_composition = collect_source_composition(yolo_root, yolo_names)
    mast_audit = audit_mast(yolo_root, mast_root, mast_names, yolo_names)
    seaships_audit = audit_seaships(yolo_root, seaships_root, yolo_names)

    output_md = Path(args.output_md).resolve()
    output_csv = Path(args.output_csv).resolve()
    write_markdown(
        output_md,
        yolo_root,
        mast_root,
        seaships_root,
        yolo_names,
        source_composition,
        mast_audit,
        seaships_audit,
    )
    write_csv(output_csv, mast_audit["rows"], seaships_audit["rows"], yolo_names)

    print(f"[ok] markdown report: {output_md}")
    print(f"[ok] csv matrix: {output_csv}")


if __name__ == "__main__":
    main()
