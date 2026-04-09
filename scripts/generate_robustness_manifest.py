import argparse
import csv
import os
import re
import statistics
import unicodedata
from collections import Counter
from pathlib import Path

import yaml

try:
    from PIL import Image, ImageStat
except ImportError as exc:  # pragma: no cover - runtime dependency
    raise SystemExit("Pillow is required for brightness grouping. Install it with `pip install pillow`.") from exc


IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
BRIGHTNESS_GROUPS = (
    ("brightness_low", "weak-light approx"),
    ("brightness_mid", "normal-light"),
    ("brightness_high", "strong-light approx"),
)
SIZE_GROUPS = (
    ("size_small", "small-target"),
    ("size_medium", "medium-target"),
    ("size_large", "large-target"),
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate robustness-group manifests and dataset yamls for grouped YOLO evaluation.")
    parser.add_argument("--data", type=str, required=True, help="Path to the base dataset.yaml.")
    parser.add_argument("--split", type=str, default="test", help="Dataset split to analyze, usually test.")
    parser.add_argument("--imgsz", type=int, default=640, help="Reference image size used for small/medium/large target buckets.")
    parser.add_argument("--output-dir", type=str, default="outputs/robustness", help="Directory to write manifests, image lists, and group yamls.")
    parser.add_argument("--scene-labels", type=str, default="", help="Optional CSV with columns image,scene_group[,notes] for manual scene groups such as backlit/foggy.")
    return parser.parse_args()


def load_yaml(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def normalize_split_values(split_value) -> list[str]:
    if isinstance(split_value, (list, tuple)):
        return [str(item) for item in split_value if str(item).strip()]
    if isinstance(split_value, str) and split_value.strip():
        return [split_value]
    return []


def resolve_split_entries(dataset_root: Path, split_value) -> list[Path]:
    entries = []
    for raw_value in normalize_split_values(split_value):
        entry = Path(raw_value)
        if not entry.is_absolute():
            entry = dataset_root / raw_value
        entries.append(entry.resolve())
    return entries


def absolutize_split_value(dataset_root: Path, split_value):
    if isinstance(split_value, (list, tuple)):
        values = []
        for item in split_value:
            if not str(item).strip():
                continue
            entry = Path(str(item))
            if not entry.is_absolute():
                entry = dataset_root / str(item)
            values.append(str(entry.resolve()))
        return values
    if isinstance(split_value, str) and split_value.strip():
        entry = Path(split_value)
        if not entry.is_absolute():
            entry = dataset_root / split_value
        return str(entry.resolve())
    return ""


def load_image_paths_from_entry(entry: Path) -> list[Path]:
    if entry.is_dir():
        return sorted(path for path in entry.rglob("*") if path.suffix.lower() in IMAGE_EXTS)
    if entry.is_file() and entry.suffix.lower() == ".txt":
        paths = []
        for raw_line in entry.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue
            image_path = Path(line)
            if not image_path.is_absolute():
                image_path = (entry.parent / image_path).resolve()
            if image_path.suffix.lower() in IMAGE_EXTS:
                paths.append(image_path)
        return sorted(dict.fromkeys(paths))
    return []


def load_split_images(data_path: Path, config: dict, split: str) -> list[Path]:
    dataset_root = data_path.parent
    images: list[Path] = []
    for entry in resolve_split_entries(dataset_root, config.get(split)):
        if not entry.exists():
            continue
        images.extend(load_image_paths_from_entry(entry))
    return sorted(dict.fromkeys(images))


def safe_relative(path: Path, base: Path) -> str:
    try:
        return path.resolve().relative_to(base.resolve()).as_posix()
    except ValueError:
        return path.name


def resolve_label_path(image_path: Path) -> Path:
    marker = f"{os.sep}images{os.sep}"
    image_text = str(image_path)
    if marker in image_text:
        return Path(image_text.replace(marker, f"{os.sep}labels{os.sep}", 1)).with_suffix(".txt")
    return image_path.with_suffix(".txt")


def size_bucket(width: float, height: float, imgsz: int) -> str:
    area = width * height * imgsz * imgsz
    if area < 32 * 32:
        return "size_small"
    if area < 96 * 96:
        return "size_medium"
    return "size_large"


def read_label_stats(label_path: Path, imgsz: int) -> tuple[Counter, int]:
    bucket_counter: Counter = Counter()
    total_boxes = 0
    if not label_path.exists():
        return bucket_counter, total_boxes

    text = label_path.read_text(encoding="utf-8").strip()
    if not text:
        return bucket_counter, total_boxes

    for line in text.splitlines():
        parts = line.split()
        if len(parts) != 5:
            continue
        try:
            box_w = float(parts[3])
            box_h = float(parts[4])
        except ValueError:
            continue
        bucket_counter[size_bucket(box_w, box_h, imgsz)] += 1
        total_boxes += 1
    return bucket_counter, total_boxes


def compute_brightness(image_path: Path) -> float:
    with Image.open(image_path) as image:
        grayscale = image.convert("L")
        return float(ImageStat.Stat(grayscale).mean[0])


def split_evenly(items: list[dict], group_defs: tuple[tuple[str, str], ...]) -> list[tuple[tuple[str, str], list[dict]]]:
    base_size, remainder = divmod(len(items), len(group_defs))
    chunks = []
    start = 0
    for index, group_def in enumerate(group_defs):
        chunk_size = base_size + (1 if index < remainder else 0)
        end = start + chunk_size
        chunks.append((group_def, items[start:end]))
        start = end
    return chunks


def slugify(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", value)
    ascii_value = normalized.encode("ascii", "ignore").decode("ascii")
    slug = re.sub(r"[^a-zA-Z0-9]+", "_", ascii_value).strip("_").lower()
    return slug


def unique_group_name(base_name: str, used_names: set[str], fallback_prefix: str) -> str:
    candidate = base_name or fallback_prefix
    if candidate not in used_names:
        used_names.add(candidate)
        return candidate

    suffix = 2
    while f"{candidate}_{suffix}" in used_names:
        suffix += 1
    resolved = f"{candidate}_{suffix}"
    used_names.add(resolved)
    return resolved


def collect_image_records(image_paths: list[Path], dataset_root: Path, imgsz: int) -> list[dict]:
    records = []
    for image_path in image_paths:
        label_path = resolve_label_path(image_path)
        size_counts, total_boxes = read_label_stats(label_path, imgsz)
        records.append(
            {
                "image_path": image_path.resolve(),
                "image_id": safe_relative(image_path, dataset_root),
                "brightness": compute_brightness(image_path),
                "size_counts": size_counts,
                "size_groups": sorted(size_counts.keys()),
                "box_count": total_boxes,
            }
        )
    return records


def build_brightness_groups(records: list[dict]) -> list[dict]:
    ordered_records = sorted(records, key=lambda item: item["brightness"])
    groups = []
    for (group_name, display_name), members in split_evenly(ordered_records, BRIGHTNESS_GROUPS):
        brightness_values = [item["brightness"] for item in members]
        groups.append(
            {
                "category": "brightness",
                "group_name": group_name,
                "display_name": display_name,
                "paper_label": display_name,
                "records": members,
                "image_count": len(members),
                "box_count": sum(item["box_count"] for item in members),
                "brightness_min": min(brightness_values) if brightness_values else "",
                "brightness_mean": statistics.mean(brightness_values) if brightness_values else "",
                "brightness_max": max(brightness_values) if brightness_values else "",
                "notes": "Automatic grouping by global mean luminance. Suitable for weak/normal/strong light approximation, not for backlit detection.",
                "source": "auto",
            }
        )
    return groups


def build_size_groups(records: list[dict]) -> list[dict]:
    groups = []
    for group_name, display_name in SIZE_GROUPS:
        members = [item for item in records if item["size_counts"].get(group_name, 0) > 0]
        groups.append(
            {
                "category": "size",
                "group_name": group_name,
                "display_name": display_name,
                "paper_label": display_name,
                "records": members,
                "image_count": len(members),
                "box_count": sum(item["size_counts"].get(group_name, 0) for item in members),
                "brightness_min": "",
                "brightness_mean": "",
                "brightness_max": "",
                "notes": (
                    "Images are included when they contain at least one box in this size bucket, "
                    "so size groups can overlap."
                ),
                "source": "auto",
            }
        )
    return groups


def build_manual_scene_groups(scene_labels_path: Path, records: list[dict]) -> list[dict]:
    record_lookup = {}
    ambiguous_keys: set[str] = set()
    for record in records:
        image_path = record["image_path"]
        keys = {
            record["image_id"].lower(),
            image_path.name.lower(),
            image_path.stem.lower(),
        }
        for key in keys:
            if key in record_lookup:
                ambiguous_keys.add(key)
            else:
                record_lookup[key] = record
    for key in ambiguous_keys:
        record_lookup.pop(key, None)

    groups: dict[str, dict] = {}
    used_names: set[str] = set()
    with scene_labels_path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            image_key = (row.get("image") or "").strip().replace("\\", "/").lower()
            scene_group = (row.get("scene_group") or "").strip()
            if not image_key or not scene_group:
                continue

            record = record_lookup.get(image_key)
            if record is None:
                image_key = Path(image_key).name.lower()
                record = record_lookup.get(image_key)
            if record is None:
                image_key = Path(image_key).stem.lower()
                record = record_lookup.get(image_key)
            if record is None:
                print(f"[scene] Skipping unknown image reference: {row.get('image', '')}")
                continue

            group = groups.get(scene_group)
            if group is None:
                group_name = unique_group_name(slugify(scene_group), used_names, "scene_group")
                group = {
                    "category": "scene",
                    "group_name": group_name,
                    "display_name": scene_group,
                    "paper_label": scene_group,
                    "records": [],
                    "image_count": 0,
                    "box_count": 0,
                    "brightness_min": "",
                    "brightness_mean": "",
                    "brightness_max": "",
                    "notes": "Manual scene group from CSV annotations. Useful for backlit/foggy/rainy categories.",
                    "source": "manual",
                }
                groups[scene_group] = group
            if record not in group["records"]:
                group["records"].append(record)

    for group in groups.values():
        group["image_count"] = len(group["records"])
        group["box_count"] = sum(record["box_count"] for record in group["records"])
    return sorted(groups.values(), key=lambda item: item["group_name"])


def write_scene_template(output_path: Path, records: list[dict]) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["image", "scene_group", "notes"])
        writer.writeheader()
        for record in records:
            writer.writerow({"image": record["image_id"], "scene_group": "", "notes": ""})


def write_group_assets(output_dir: Path, dataset_root: Path, config: dict, groups: list[dict]) -> None:
    lists_dir = output_dir / "lists"
    yamls_dir = output_dir / "yamls"
    lists_dir.mkdir(parents=True, exist_ok=True)
    yamls_dir.mkdir(parents=True, exist_ok=True)

    for group in groups:
        list_path = (lists_dir / f"{group['group_name']}.txt").resolve()
        yaml_path = (yamls_dir / f"{group['group_name']}.yaml").resolve()

        image_lines = [str(record["image_path"]) for record in group["records"]]
        list_path.write_text("\n".join(image_lines) + ("\n" if image_lines else ""), encoding="utf-8")

        group_yaml = {
            "train": absolutize_split_value(dataset_root, config.get("train", "")),
            "val": absolutize_split_value(dataset_root, config.get("val", "")),
            "test": str(list_path),
            "names": config["names"],
        }
        yaml_path.write_text(yaml.safe_dump(group_yaml, sort_keys=False, allow_unicode=True), encoding="utf-8")

        group["group_list"] = str(list_path)
        group["group_yaml"] = str(yaml_path)


def write_manifest_csv(output_path: Path, groups: list[dict]) -> None:
    fieldnames = [
        "category",
        "group_name",
        "display_name",
        "paper_label",
        "source",
        "image_count",
        "box_count",
        "brightness_min",
        "brightness_mean",
        "brightness_max",
        "group_list",
        "group_yaml",
        "notes",
    ]
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for group in groups:
            writer.writerow({key: group.get(key, "") for key in fieldnames})


def write_manifest_markdown(output_path: Path, data_path: Path, split: str, groups: list[dict]) -> None:
    lines = [
        "# Robustness Group Manifest",
        "",
        f"- dataset: `{data_path}`",
        f"- split: `{split}`",
        f"- groups: `{len(groups)}`",
        "",
        "| category | group_name | display_name | images | boxes | source | notes |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for group in groups:
        lines.append(
            f"| {group['category']} | {group['group_name']} | {group['display_name']} | "
            f"{group['image_count']} | {group['box_count']} | {group['source']} | {group['notes']} |"
        )
    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    args = parse_args()
    data_path = Path(args.data).resolve()
    config = load_yaml(data_path)
    dataset_root = data_path.parent
    output_dir = Path(args.output_dir).resolve()

    image_paths = load_split_images(data_path, config, args.split)
    if not image_paths:
        raise SystemExit(f"No images found for split '{args.split}' in {data_path}")

    records = collect_image_records(image_paths, dataset_root, args.imgsz)
    groups = build_brightness_groups(records) + build_size_groups(records)

    template_path = output_dir / "manual_scene_labels_template.csv"
    write_scene_template(template_path, records)

    if args.scene_labels:
        scene_labels_path = Path(args.scene_labels).resolve()
        if scene_labels_path.exists():
            groups.extend(build_manual_scene_groups(scene_labels_path, records))
        else:
            print(f"[scene] Scene-label CSV not found: {scene_labels_path}")

    groups = sorted(groups, key=lambda item: (item["category"], item["group_name"]))
    write_group_assets(output_dir, dataset_root, config, groups)
    write_manifest_csv(output_dir / "robustness_groups.csv", groups)
    write_manifest_markdown(output_dir / "robustness_groups.md", data_path, args.split, groups)

    print(f"Wrote {len(groups)} robustness groups to {output_dir}")
    print(f"Manual scene-label template: {template_path}")
    for group in groups:
        print(
            f"- {group['group_name']}: category={group['category']} "
            f"images={group['image_count']} boxes={group['box_count']}"
        )


if __name__ == "__main__":
    main()
