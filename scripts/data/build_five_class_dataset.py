import argparse
import shutil
import zipfile
from collections import Counter
from pathlib import Path

import yaml


IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
TARGET_NAMES = ["ship", "boat", "buoy", "person", "dock"]
TARGET_NAME_TO_ID = {name: idx for idx, name in enumerate(TARGET_NAMES)}
WATERSCENES_ARCHIVE_NAMES = {
    0: "pier",
    1: "buoy",
    2: "sailor",
    3: "ship",
    4: "boat",
    5: "vessel",
    6: "kayak",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build a 5-class dataset by extending the v3 core set with WaterScenes dock annotations."
    )
    parser.add_argument("--base-root", type=str, required=True, help="Base YOLO dataset root, e.g. yolo_format_v3.")
    parser.add_argument(
        "--waterscenes-root",
        type=str,
        default="",
        help="WaterScenes YOLO detection dataset root containing dataset.yaml + train/val/test.",
    )
    parser.add_argument("--waterscenes-image-zip", type=str, default="", help="Official WaterScenes image.zip path.")
    parser.add_argument(
        "--waterscenes-detection-zip",
        type=str,
        default="",
        help="Official WaterScenes detection.zip path.",
    )
    parser.add_argument(
        "--waterscenes-splits-root",
        type=str,
        default="",
        help="Directory containing WaterScenes train.txt / val.txt / test.txt.",
    )
    parser.add_argument("--output-root", type=str, required=True, help="Output 5-class dataset root.")
    parser.add_argument("--seed", type=int, default=42, help="Reserved for future stable re-splitting extensions.")
    return parser.parse_args()


def load_yaml(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def build_name_map(names: dict | list) -> dict[int, str]:
    if isinstance(names, dict):
        return {int(k): str(v) for k, v in names.items()}
    return {idx: str(name) for idx, name in enumerate(names)}


def validate_waterscenes_inputs(args: argparse.Namespace) -> str:
    if args.waterscenes_root:
        return "root"

    if args.waterscenes_image_zip and args.waterscenes_detection_zip and args.waterscenes_splits_root:
        return "archives"

    raise ValueError(
        "Provide either --waterscenes-root or all of "
        "--waterscenes-image-zip --waterscenes-detection-zip --waterscenes-splits-root."
    )


def ensure_clean_dir(path: Path) -> None:
    if path.exists():
        shutil.rmtree(path)
    path.mkdir(parents=True, exist_ok=True)


def copy_file(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


def iter_images(image_dir: Path):
    for path in sorted(image_dir.iterdir()):
        if path.suffix.lower() in IMAGE_EXTS:
            yield path


def detect_waterscenes_split_dirs(root: Path, cfg: dict) -> dict[str, tuple[Path, Path]]:
    out: dict[str, tuple[Path, Path]] = {}
    for split in ("train", "val", "test"):
        value = cfg.get(split)
        if not value:
            raise FileNotFoundError(f"WaterScenes dataset.yaml missing split: {split}")
        image_dir = (root / value).resolve()
        label_dir = image_dir.parent / "labels"
        if not image_dir.exists() or not label_dir.exists():
            raise FileNotFoundError(f"Missing WaterScenes split dirs: {image_dir} / {label_dir}")
        out[split] = (image_dir, label_dir)
    return out


def remap_waterscenes_name(source_name: str) -> str | None:
    normalized = source_name.strip().lower()
    mapping = {
        "pier": "dock",
        "buoy": "buoy",
        "sailor": "person",
        "ship": "ship",
        "boat": "boat",
        "vessel": "ship",
        "kayak": "boat",
    }
    return mapping.get(normalized)


def convert_label_text(text: str, name_map: dict[int, str]) -> tuple[list[str], Counter]:
    out_lines: list[str] = []
    kept = Counter()
    for line in text.splitlines():
        parts = line.strip().split()
        if len(parts) != 5:
            continue
        try:
            class_id = int(float(parts[0]))
        except ValueError:
            continue
        source_name = name_map.get(class_id, "").strip()
        target_name = remap_waterscenes_name(source_name)
        if not target_name:
            continue
        target_id = TARGET_NAME_TO_ID[target_name]
        out_lines.append(" ".join([str(target_id), parts[1], parts[2], parts[3], parts[4]]))
        kept[target_name] += 1
    return out_lines, kept


def convert_label_file(label_path: Path, name_map: dict[int, str]) -> tuple[list[str], Counter]:
    return convert_label_text(label_path.read_text(encoding="utf-8", errors="ignore"), name_map)


def iter_split_entries(split_file: Path):
    for line in split_file.read_text(encoding="utf-8", errors="ignore").splitlines():
        entry = line.strip().replace("\\", "/")
        if entry:
            yield entry


def basename_from_split_entry(entry: str) -> str:
    return entry.split("/")[-1]


def archive_image_member(basename: str) -> str:
    return f"image/{basename}"


def archive_label_member(stem: str) -> str:
    return f"detection/yolo/{stem}.txt"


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
        "# Five-Class Build Summary",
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
            "## Images By Source",
            "",
        ]
    )
    for source, count in stats["images_by_source"].items():
        lines.append(f"- {source}: {count}")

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
            "## WaterScenes Classes Kept",
            "",
        ]
    )
    for name, count in stats["waterscenes_kept"].most_common():
        lines.append(f"- {name}: {count}")

    (output_root / "FIVE_CLASS_SUMMARY.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def copy_base_dataset(base_root: Path, output_root: Path, stats: dict) -> None:
    for split in ("train", "val", "test"):
        src_img_dir = base_root / split / "images"
        src_lbl_dir = base_root / split / "labels"
        dst_img_dir = output_root / split / "images"
        dst_lbl_dir = output_root / split / "labels"
        dst_img_dir.mkdir(parents=True, exist_ok=True)
        dst_lbl_dir.mkdir(parents=True, exist_ok=True)

        for image_path in iter_images(src_img_dir):
            label_path = src_lbl_dir / f"{image_path.stem}.txt"
            if not label_path.exists():
                continue
            copy_file(image_path, dst_img_dir / image_path.name)
            copy_file(label_path, dst_lbl_dir / label_path.name)
            stats["images_by_split"][split] += 1
            stats["images_by_source"]["base_v3"] += 1
            for line in label_path.read_text(encoding="utf-8", errors="ignore").splitlines():
                parts = line.strip().split()
                if len(parts) != 5:
                    continue
                try:
                    cid = int(float(parts[0]))
                except ValueError:
                    continue
                stats["boxes_by_target"][TARGET_NAMES[cid]] += 1


def merge_waterscenes_root(waterscenes_root: Path, output_root: Path, stats: dict) -> None:
    ws_cfg = load_yaml(waterscenes_root / "dataset.yaml")
    ws_names = build_name_map(ws_cfg["names"])
    split_dirs = detect_waterscenes_split_dirs(waterscenes_root, ws_cfg)

    for split, (img_dir, lbl_dir) in split_dirs.items():
        out_img_dir = output_root / split / "images"
        out_lbl_dir = output_root / split / "labels"
        for image_path in iter_images(img_dir):
            label_path = lbl_dir / f"{image_path.stem}.txt"
            if not label_path.exists():
                continue
            out_lines, kept = convert_label_file(label_path, ws_names)
            if not out_lines:
                continue
            out_name = f"waterscenes_{image_path.name}"
            (out_lbl_dir / f"{Path(out_name).stem}.txt").write_text(
                "\n".join(out_lines) + "\n", encoding="utf-8"
            )
            copy_file(image_path, out_img_dir / out_name)
            stats["images_by_split"][split] += 1
            stats["images_by_source"]["WaterScenes"] += 1
            for name, count in kept.items():
                stats["boxes_by_target"][name] += count
                stats["waterscenes_kept"][name] += count


def merge_waterscenes_archives(
    image_zip_path: Path,
    detection_zip_path: Path,
    splits_root: Path,
    output_root: Path,
    stats: dict,
) -> None:
    with zipfile.ZipFile(image_zip_path) as image_zip, zipfile.ZipFile(detection_zip_path) as detection_zip:
        image_members = set(image_zip.namelist())
        label_members = set(detection_zip.namelist())

        for split in ("train", "val", "test"):
            out_img_dir = output_root / split / "images"
            out_lbl_dir = output_root / split / "labels"
            split_file = splits_root / f"{split}.txt"
            processed = 0

            for entry in iter_split_entries(split_file):
                basename = basename_from_split_entry(entry)
                stem = Path(basename).stem
                image_member = archive_image_member(basename)
                label_member = archive_label_member(stem)
                if image_member not in image_members or label_member not in label_members:
                    continue

                label_text = detection_zip.read(label_member).decode("utf-8", errors="ignore")
                out_lines, kept = convert_label_text(label_text, WATERSCENES_ARCHIVE_NAMES)
                if not out_lines:
                    continue

                out_name = f"waterscenes_{basename}"
                out_img_path = out_img_dir / out_name
                out_lbl_path = out_lbl_dir / f"{Path(out_name).stem}.txt"

                with image_zip.open(image_member) as src, out_img_path.open("wb") as dst:
                    shutil.copyfileobj(src, dst, length=1024 * 1024)
                out_lbl_path.write_text("\n".join(out_lines) + "\n", encoding="utf-8")

                stats["images_by_split"][split] += 1
                stats["images_by_source"]["WaterScenes"] += 1
                for name, count in kept.items():
                    stats["boxes_by_target"][name] += count
                    stats["waterscenes_kept"][name] += count

                processed += 1
                if processed % 2000 == 0:
                    print(f"[waterscenes:{split}] processed={processed}")


def main() -> None:
    args = parse_args()
    base_root = Path(args.base_root).resolve()
    output_root = Path(args.output_root).resolve()
    source_mode = validate_waterscenes_inputs(args)

    ensure_clean_dir(output_root)
    for split in ("train", "val", "test"):
        (output_root / split / "images").mkdir(parents=True, exist_ok=True)
        (output_root / split / "labels").mkdir(parents=True, exist_ok=True)

    stats = {
        "images_by_split": Counter(),
        "images_by_source": Counter(),
        "boxes_by_target": Counter(),
        "waterscenes_kept": Counter(),
    }

    copy_base_dataset(base_root, output_root, stats)
    if source_mode == "root":
        merge_waterscenes_root(Path(args.waterscenes_root).resolve(), output_root, stats)
    else:
        merge_waterscenes_archives(
            image_zip_path=Path(args.waterscenes_image_zip).resolve(),
            detection_zip_path=Path(args.waterscenes_detection_zip).resolve(),
            splits_root=Path(args.waterscenes_splits_root).resolve(),
            output_root=output_root,
            stats=stats,
        )
    write_dataset_yaml(output_root)
    write_summary(output_root, stats)

    print(f"[ok] five-class dataset: {output_root}")
    print(f"[ok] dataset yaml: {output_root / 'dataset.yaml'}")
    print(f"[ok] summary: {output_root / 'FIVE_CLASS_SUMMARY.md'}")


if __name__ == "__main__":
    main()
