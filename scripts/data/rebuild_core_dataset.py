import argparse
import hashlib
import random
import shutil
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

import yaml


IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
TARGET_NAMES = ["ship", "boat", "buoy", "person"]
TARGET_NAME_TO_ID = {name: idx for idx, name in enumerate(TARGET_NAMES)}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Rebuild a semantically corrected core YOLO dataset from MAST and SeaShips."
    )
    parser.add_argument("--mast-root", type=str, required=True, help="Path to the MAST dataset root.")
    parser.add_argument("--seaships-root", type=str, required=True, help="Path to the SeaShips dataset root.")
    parser.add_argument("--output-root", type=str, required=True, help="Output dataset root.")
    parser.add_argument("--seed", type=int, default=42, help="Random seed for split assignment.")
    parser.add_argument("--train-ratio", type=float, default=0.7, help="Train split ratio.")
    parser.add_argument("--val-ratio", type=float, default=0.2, help="Validation split ratio.")
    parser.add_argument("--test-ratio", type=float, default=0.1, help="Test split ratio.")
    return parser.parse_args()


def load_yaml(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def build_name_map(names: dict | list) -> dict[int, str]:
    if isinstance(names, dict):
        return {int(k): str(v) for k, v in names.items()}
    return {idx: str(name) for idx, name in enumerate(names)}


def ensure_clean_dir(path: Path) -> None:
    if path.exists():
        shutil.rmtree(path)
    path.mkdir(parents=True, exist_ok=True)


def read_yolo_lines(path: Path) -> list[list[str]]:
    rows = []
    for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        parts = line.strip().split()
        if len(parts) != 5:
            continue
        rows.append(parts)
    return rows


def choose_split(image_stem: str, train_ratio: float, val_ratio: float, test_ratio: float) -> str:
    total = train_ratio + val_ratio + test_ratio
    train_cut = train_ratio / total
    val_cut = (train_ratio + val_ratio) / total
    digest = hashlib.sha1(image_stem.encode("utf-8")).hexdigest()
    h = int(digest[:12], 16) / float(16**12 - 1)
    if h < train_cut:
        return "train"
    if h < val_cut:
        return "val"
    return "test"


def copy_item(src_image: Path, label_lines: list[str], output_root: Path, split: str, out_name: str) -> None:
    image_out = output_root / split / "images" / out_name
    label_out = output_root / split / "labels" / f"{Path(out_name).stem}.txt"
    shutil.copy2(src_image, image_out)
    label_out.write_text("\n".join(label_lines) + ("\n" if label_lines else ""), encoding="utf-8")


def parse_seaships_boxes(xml_path: Path) -> list[tuple[str, tuple[int, int, int, int]]]:
    tree = ET.parse(xml_path)
    root = tree.getroot()
    size_node = root.find("size")
    width = int(float(size_node.findtext("width", default="0"))) if size_node is not None else 0
    height = int(float(size_node.findtext("height", default="0"))) if size_node is not None else 0
    if width <= 0 or height <= 0:
        raise ValueError(f"Invalid image size in {xml_path}")

    rows = []
    for obj in root.findall(".//object"):
        name = (obj.findtext("name") or "").strip()
        box = obj.find("bndbox")
        if not name or box is None:
            continue
        xmin = int(float(box.findtext("xmin", default="0")))
        ymin = int(float(box.findtext("ymin", default="0")))
        xmax = int(float(box.findtext("xmax", default="0")))
        ymax = int(float(box.findtext("ymax", default="0")))
        rows.append((name, (width, height, xmin, ymin, xmax, ymax)))
    return rows


def xyxy_to_yolo(width: int, height: int, xmin: int, ymin: int, xmax: int, ymax: int) -> tuple[float, float, float, float]:
    xmin = max(0, min(xmin, width))
    xmax = max(0, min(xmax, width))
    ymin = max(0, min(ymin, height))
    ymax = max(0, min(ymax, height))
    box_w = max(0.0, xmax - xmin)
    box_h = max(0.0, ymax - ymin)
    cx = xmin + box_w / 2.0
    cy = ymin + box_h / 2.0
    return cx / width, cy / height, box_w / width, box_h / height


def format_yolo_line(class_id: int, x: float, y: float, w: float, h: float) -> str:
    return f"{class_id} {x:.6f} {y:.6f} {w:.6f} {h:.6f}"


def rebuild_mast(
    mast_root: Path,
    output_root: Path,
    train_ratio: float,
    val_ratio: float,
    test_ratio: float,
    stats: dict,
) -> None:
    mast_yaml = load_yaml(mast_root / "data.yaml")
    mast_names = build_name_map(mast_yaml["names"])

    # Semantically corrected mapping decided from source-name audit and image spot checks.
    mast_map = {
        "a": "ship",
        "buoy": "buoy",
        "civilianship": "ship",
        "container": "ship",
        "cruise": "ship",
        "fish-b": "boat",
        "fishing ship": "ship",
        "human": "person",
        "tug boat": "boat",
        "warship1": "ship",
        "warship2": "ship",
    }

    image_dir = mast_root / "train" / "images"
    label_dir = mast_root / "train" / "labels"

    for label_path in sorted(label_dir.glob("*.txt")):
        image_path = image_dir / f"{label_path.stem}.jpg"
        if not image_path.exists():
            continue

        out_lines = []
        source_classes = Counter()
        for parts in read_yolo_lines(label_path):
            class_id = int(float(parts[0]))
            src_name = mast_names[class_id]
            target_name = mast_map.get(src_name)
            if not target_name:
                continue
            target_id = TARGET_NAME_TO_ID[target_name]
            out_lines.append(" ".join([str(target_id), parts[1], parts[2], parts[3], parts[4]]))
            source_classes[src_name] += 1
            stats["boxes_by_target"][target_name] += 1
            stats["boxes_by_source_dataset"]["MAST"] += 1
            stats["mast_source_class_kept"][src_name] += 1

        if not out_lines:
            continue

        split = choose_split(f"MAST::{label_path.stem}", train_ratio, val_ratio, test_ratio)
        out_name = f"mast_{image_path.name}"
        copy_item(image_path, out_lines, output_root, split, out_name)
        stats["images_by_split"][split] += 1
        stats["images_by_source_dataset"]["MAST"] += 1


def rebuild_seaships(
    seaships_root: Path,
    output_root: Path,
    train_ratio: float,
    val_ratio: float,
    test_ratio: float,
    stats: dict,
) -> None:
    image_dir = seaships_root / "JPEGImages"
    xml_dir = seaships_root / "Annotations"

    seaships_map = {
        "fishing boat": "boat",
        "ore carrier": "ship",
        "passenger ship": "ship",
        "container ship": "ship",
        "bulk cargo carrier": "ship",
        "general cargo ship": "ship",
    }

    for xml_path in sorted(xml_dir.glob("*.xml")):
        image_path = image_dir / f"{xml_path.stem}.jpg"
        if not image_path.exists():
            continue

        out_lines = []
        try:
            rows = parse_seaships_boxes(xml_path)
        except Exception:
            continue

        for source_name, box in rows:
            target_name = seaships_map.get(source_name)
            if not target_name:
                continue
            width, height, xmin, ymin, xmax, ymax = box
            x, y, w, h = xyxy_to_yolo(width, height, xmin, ymin, xmax, ymax)
            if w <= 0 or h <= 0:
                continue
            target_id = TARGET_NAME_TO_ID[target_name]
            out_lines.append(format_yolo_line(target_id, x, y, w, h))
            stats["boxes_by_target"][target_name] += 1
            stats["boxes_by_source_dataset"]["SeaShips"] += 1
            stats["seaships_source_class_kept"][source_name] += 1

        if not out_lines:
            continue

        split = choose_split(f"SeaShips::{xml_path.stem}", train_ratio, val_ratio, test_ratio)
        out_name = f"seaships_{image_path.name}"
        copy_item(image_path, out_lines, output_root, split, out_name)
        stats["images_by_split"][split] += 1
        stats["images_by_source_dataset"]["SeaShips"] += 1


def write_dataset_yaml(output_root: Path) -> None:
    data = {
        "train": "train/images",
        "val": "val/images",
        "test": "test/images",
        "names": {idx: name for idx, name in enumerate(TARGET_NAMES)},
    }
    (output_root / "dataset.yaml").write_text(
        yaml.safe_dump(data, allow_unicode=False, sort_keys=False),
        encoding="utf-8",
    )


def write_summary(output_root: Path, stats: dict) -> None:
    lines = [
        "# Rebuild Summary",
        "",
        "## Target Classes",
        "",
        ", ".join(TARGET_NAMES),
        "",
        "## Images By Split",
        "",
    ]
    for split in ("train", "val", "test"):
        lines.append(f"- {split}: {stats['images_by_split'][split]}")

    lines.extend(
        [
            "",
            "## Images By Source Dataset",
            "",
        ]
    )
    for key, value in stats["images_by_source_dataset"].items():
        lines.append(f"- {key}: {value}")

    lines.extend(
        [
            "",
            "## Boxes By Target Class",
            "",
        ]
    )
    for name in TARGET_NAMES:
        lines.append(f"- {name}: {stats['boxes_by_target'][name]}")

    lines.extend(
        [
            "",
            "## MAST Classes Kept",
            "",
        ]
    )
    for name, value in stats["mast_source_class_kept"].most_common():
        lines.append(f"- {name}: {value}")

    lines.extend(
        [
            "",
            "## SeaShips Classes Kept",
            "",
        ]
    )
    for name, value in stats["seaships_source_class_kept"].most_common():
        lines.append(f"- {name}: {value}")

    (output_root / "REBUILD_SUMMARY.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    args = parse_args()
    if abs((args.train_ratio + args.val_ratio + args.test_ratio) - 1.0) > 1e-6:
        raise SystemExit("train/val/test ratios must sum to 1.0")

    mast_root = Path(args.mast_root).resolve()
    seaships_root = Path(args.seaships_root).resolve()
    output_root = Path(args.output_root).resolve()

    random.seed(args.seed)

    ensure_clean_dir(output_root)
    for split in ("train", "val", "test"):
        (output_root / split / "images").mkdir(parents=True, exist_ok=True)
        (output_root / split / "labels").mkdir(parents=True, exist_ok=True)

    stats = {
        "images_by_split": Counter(),
        "images_by_source_dataset": Counter(),
        "boxes_by_target": Counter(),
        "boxes_by_source_dataset": Counter(),
        "mast_source_class_kept": Counter(),
        "seaships_source_class_kept": Counter(),
    }

    rebuild_mast(
        mast_root=mast_root,
        output_root=output_root,
        train_ratio=args.train_ratio,
        val_ratio=args.val_ratio,
        test_ratio=args.test_ratio,
        stats=stats,
    )
    rebuild_seaships(
        seaships_root=seaships_root,
        output_root=output_root,
        train_ratio=args.train_ratio,
        val_ratio=args.val_ratio,
        test_ratio=args.test_ratio,
        stats=stats,
    )

    write_dataset_yaml(output_root)
    write_summary(output_root, stats)

    print(f"[ok] rebuilt dataset at {output_root}")
    print(f"[ok] dataset yaml: {output_root / 'dataset.yaml'}")
    print(f"[ok] summary: {output_root / 'REBUILD_SUMMARY.md'}")


if __name__ == "__main__":
    main()
