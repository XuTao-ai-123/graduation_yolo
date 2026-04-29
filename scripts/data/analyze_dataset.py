import argparse
from collections import Counter
from pathlib import Path

import yaml

try:
    from PIL import Image
except ImportError:  # pragma: no cover - optional dependency
    Image = None


IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Audit a YOLO-format dataset and print split/class statistics.")
    parser.add_argument("--data", type=str, required=True, help="Path to dataset.yaml.")
    parser.add_argument("--imgsz", type=int, default=640, help="Reference training image size used for size buckets.")
    parser.add_argument(
        "--sample-images",
        type=int,
        default=200,
        help="Number of images sampled per split when checking original image resolutions.",
    )
    return parser.parse_args()


def load_yaml(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def resolve_image_dir(dataset_root: Path, split_path: str) -> Path:
    return (dataset_root / split_path).resolve()


def resolve_label_dir(image_dir: Path) -> Path:
    return image_dir.parent / "labels"


def build_name_map(names: dict | list) -> dict[int, str]:
    if isinstance(names, dict):
        return {int(k): str(v) for k, v in names.items()}
    return {idx: str(name) for idx, name in enumerate(names)}


def size_bucket(width: float, height: float, imgsz: int) -> str:
    area = width * height * imgsz * imgsz
    if area < 32 * 32:
        return "small"
    if area < 96 * 96:
        return "medium"
    return "large"


def sample_dimensions(image_dir: Path, limit: int) -> tuple[str, str, int] | None:
    if Image is None or limit <= 0:
        return None

    sampled = []
    for path in sorted(image_dir.iterdir()):
        if path.suffix.lower() not in IMAGE_EXTS:
            continue
        with Image.open(path) as image:
            sampled.append(image.size)
        if len(sampled) >= limit:
            break

    if not sampled:
        return None

    widths = [w for w, _ in sampled]
    heights = [h for _, h in sampled]
    return f"{min(widths)}-{max(widths)}", f"{min(heights)}-{max(heights)}", len(set(sampled))


def audit_split(split: str, image_dir: Path, label_dir: Path, name_map: dict[int, str], imgsz: int) -> dict:
    images = sorted(path for path in image_dir.iterdir() if path.suffix.lower() in IMAGE_EXTS)
    labels = sorted(label_dir.glob("*.txt"))

    image_stems = {path.stem for path in images}
    label_stems = {path.stem for path in labels}

    class_counter = Counter()
    bucket_counter = Counter()
    empty_labels = 0
    bad_rows = 0
    total_boxes = 0

    for label_path in labels:
        text = label_path.read_text(encoding="utf-8").strip()
        if not text:
            empty_labels += 1
            continue

        for line in text.splitlines():
            parts = line.split()
            if len(parts) != 5:
                bad_rows += 1
                continue

            try:
                class_id = int(float(parts[0]))
                box_w = float(parts[3])
                box_h = float(parts[4])
            except ValueError:
                bad_rows += 1
                continue

            class_counter[class_id] += 1
            bucket_counter[size_bucket(box_w, box_h, imgsz)] += 1
            total_boxes += 1

    return {
        "split": split,
        "images": len(images),
        "labels": len(labels),
        "boxes": total_boxes,
        "missing_labels": len(image_stems - label_stems),
        "orphan_labels": len(label_stems - image_stems),
        "empty_labels": empty_labels,
        "bad_rows": bad_rows,
        "class_counter": class_counter,
        "bucket_counter": bucket_counter,
        "name_map": name_map,
    }


def print_split_report(report: dict, dims: tuple[str, str, int] | None) -> None:
    print(
        f"[{report['split']}] images={report['images']} labels={report['labels']} "
        f"boxes={report['boxes']} missing_labels={report['missing_labels']} "
        f"orphan_labels={report['orphan_labels']} empty_labels={report['empty_labels']} "
        f"bad_rows={report['bad_rows']}"
    )
    avg_boxes = report["boxes"] / report["images"] if report["images"] else 0.0
    print(f"  avg_boxes_per_image={avg_boxes:.3f}")
    print(
        "  size_buckets="
        f"small:{report['bucket_counter'].get('small', 0)} "
        f"medium:{report['bucket_counter'].get('medium', 0)} "
        f"large:{report['bucket_counter'].get('large', 0)}"
    )
    if dims is not None:
        width_range, height_range, unique_sizes = dims
        print(
            f"  sampled_image_sizes width:{width_range} height:{height_range} "
            f"unique_sizes:{unique_sizes}"
        )
    for class_id, count in sorted(report["class_counter"].items()):
        class_name = report["name_map"].get(class_id, "?")
        print(f"  class {class_id} ({class_name}): {count}")


def main() -> None:
    args = parse_args()
    data_path = Path(args.data).resolve()
    config = load_yaml(data_path)
    dataset_root = data_path.parent
    name_map = build_name_map(config["names"])

    print(f"dataset_yaml={data_path}")
    print(f"dataset_root={dataset_root}")
    print(f"classes={len(name_map)} -> {', '.join(name_map.values())}")

    total_class_counter = Counter()
    total_bucket_counter = Counter()
    total_images = 0
    total_boxes = 0

    for split in ("train", "val", "test"):
        image_dir = resolve_image_dir(dataset_root, config[split])
        label_dir = resolve_label_dir(image_dir)
        report = audit_split(split, image_dir, label_dir, name_map, args.imgsz)
        dims = sample_dimensions(image_dir, args.sample_images)
        print_split_report(report, dims)
        total_class_counter.update(report["class_counter"])
        total_bucket_counter.update(report["bucket_counter"])
        total_images += report["images"]
        total_boxes += report["boxes"]

    print(
        f"[overall] images={total_images} boxes={total_boxes} "
        f"avg_boxes_per_image={(total_boxes / total_images) if total_images else 0.0:.3f}"
    )
    print(
        "  size_buckets="
        f"small:{total_bucket_counter.get('small', 0)} "
        f"medium:{total_bucket_counter.get('medium', 0)} "
        f"large:{total_bucket_counter.get('large', 0)}"
    )
    for class_id, count in sorted(total_class_counter.items()):
        print(f"  class {class_id} ({name_map.get(class_id, '?')}): {count}")


if __name__ == "__main__":
    main()
