import argparse
import csv
import shutil
from pathlib import Path

from ultralytics import YOLO


IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate YOLO pseudo labels from unlabeled images using a teacher model.")
    parser.add_argument("--weights", type=str, required=True, help="Teacher model weights (.pt).")
    parser.add_argument("--source", type=str, required=True, help="Unlabeled image directory.")
    parser.add_argument("--output-root", type=str, required=True, help="Output root with images/ and labels/.")
    parser.add_argument("--imgsz", type=int, default=640)
    parser.add_argument("--conf", type=float, default=0.35)
    parser.add_argument("--iou", type=float, default=0.60)
    parser.add_argument("--max-det", type=int, default=100)
    parser.add_argument("--device", type=str, default="0")
    parser.add_argument(
        "--keep-empty",
        action="store_true",
        help="Keep images with empty pseudo labels. By default empty detections are dropped.",
    )
    return parser.parse_args()


def iter_images(source: Path) -> list[Path]:
    return sorted([p for p in source.rglob("*") if p.is_file() and p.suffix.lower() in IMAGE_EXTS])


def main() -> None:
    args = parse_args()
    source_dir = Path(args.source).resolve()
    output_root = Path(args.output_root).resolve()
    out_images = output_root / "images"
    out_labels = output_root / "labels"
    out_images.mkdir(parents=True, exist_ok=True)
    out_labels.mkdir(parents=True, exist_ok=True)

    image_paths = iter_images(source_dir)
    if not image_paths:
        raise SystemExit(f"No images found under {source_dir}")

    model = YOLO(args.weights)
    results = model.predict(
        source=[str(p) for p in image_paths],
        imgsz=args.imgsz,
        conf=args.conf,
        iou=args.iou,
        max_det=args.max_det,
        device=args.device,
        stream=True,
        verbose=False,
    )

    rows = []
    kept = 0
    dropped = 0
    total_boxes = 0
    for idx, result in enumerate(results):
        src_path = Path(result.path)
        rel = src_path.relative_to(source_dir) if src_path.is_relative_to(source_dir) else Path(src_path.name)
        rel_parent = rel.parent
        stem = rel.stem

        dst_img = out_images / rel_parent / f"{stem}{src_path.suffix.lower()}"
        dst_lbl = out_labels / rel_parent / f"{stem}.txt"
        dst_img.parent.mkdir(parents=True, exist_ok=True)
        dst_lbl.parent.mkdir(parents=True, exist_ok=True)

        boxes = result.boxes
        if boxes is None or boxes.xywhn is None or len(boxes) == 0:
            if args.keep_empty:
                shutil.copy2(src_path, dst_img)
                dst_lbl.write_text("", encoding="utf-8")
                rows.append(
                    {
                        "source_image": str(src_path),
                        "pseudo_image": str(dst_img),
                        "pseudo_label": str(dst_lbl),
                        "boxes": 0,
                        "dropped": 0,
                    }
                )
                kept += 1
            else:
                dropped += 1
            continue

        xywhn = boxes.xywhn.cpu().numpy()
        cls = boxes.cls.cpu().numpy().astype(int)
        lines = []
        for c, box in zip(cls, xywhn):
            x, y, w, h = box.tolist()
            lines.append(f"{c} {x:.6f} {y:.6f} {w:.6f} {h:.6f}")

        shutil.copy2(src_path, dst_img)
        dst_lbl.write_text("\n".join(lines) + "\n", encoding="utf-8")
        kept += 1
        total_boxes += len(lines)
        rows.append(
            {
                "source_image": str(src_path),
                "pseudo_image": str(dst_img),
                "pseudo_label": str(dst_lbl),
                "boxes": len(lines),
                "dropped": 0,
            }
        )

        if (idx + 1) % 200 == 0:
            print(f"[pseudo] processed={idx + 1} kept={kept} dropped={dropped} boxes={total_boxes}")

    summary = output_root / "pseudo_label_summary.csv"
    with summary.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(
            f, fieldnames=["source_image", "pseudo_image", "pseudo_label", "boxes", "dropped"]
        )
        writer.writeheader()
        writer.writerows(rows)

    print(f"Teacher weights: {Path(args.weights).resolve()}")
    print(f"Source images: {len(image_paths)}")
    print(f"Kept pseudo images: {kept}")
    print(f"Dropped empty images: {dropped}")
    print(f"Pseudo boxes: {total_boxes}")
    print(f"Output root: {output_root}")
    print(f"Summary: {summary}")


if __name__ == "__main__":
    main()
