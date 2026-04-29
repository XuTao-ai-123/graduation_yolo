import argparse
import csv
import random
import shutil
from pathlib import Path

import numpy as np
import yaml
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter


IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Build an expanded YOLO dataset with water-scene photometric augmentation "
            "(brightness/contrast, noise, fog, rain, glare, reflection)."
        )
    )
    parser.add_argument("--data", type=str, required=True, help="Base dataset.yaml path.")
    parser.add_argument("--output-root", type=str, required=True, help="Output dataset root directory.")
    parser.add_argument(
        "--target-total-images",
        type=int,
        default=8000,
        help="Target total image count after expansion (train+val+test).",
    )
    parser.add_argument(
        "--max-aug-per-source",
        type=int,
        default=4,
        help="Maximum generated augmented copies per source train image.",
    )
    parser.add_argument("--seed", type=int, default=42, help="Random seed.")
    parser.add_argument(
        "--force-overwrite",
        action="store_true",
        help="Delete output-root before writing.",
    )
    parser.add_argument(
        "--link-original",
        action="store_true",
        help="Use hard links for original images/labels when possible (faster, less disk).",
    )
    return parser.parse_args()


def load_yaml(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def resolve_split(dataset_root: Path, split_value: str) -> Path:
    split_path = Path(split_value)
    if not split_path.is_absolute():
        split_path = (dataset_root / split_path).resolve()
    return split_path


def image_files(image_dir: Path) -> list[Path]:
    return sorted([p for p in image_dir.iterdir() if p.is_file() and p.suffix.lower() in IMAGE_EXTS])


def copy_or_link(src: Path, dst: Path, use_link: bool) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    if use_link:
        try:
            if dst.exists():
                dst.unlink()
            dst.hardlink_to(src)
            return
        except OSError:
            pass
    shutil.copy2(src, dst)


def yolo_label_for(image_path: Path) -> Path:
    return image_path.parent.parent / "labels" / f"{image_path.stem}.txt"


def add_noise(img: Image.Image, rng: random.Random) -> Image.Image:
    arr = np.array(img).astype(np.float32)
    sigma = rng.uniform(6.0, 18.0)
    noise = np.random.normal(0.0, sigma, arr.shape).astype(np.float32)
    arr = np.clip(arr + noise, 0, 255).astype(np.uint8)
    return Image.fromarray(arr)


def add_fog(img: Image.Image, rng: random.Random) -> Image.Image:
    width, height = img.size
    fog_strength = rng.uniform(0.10, 0.28)
    fog = Image.new("RGB", (width, height), (255, 255, 255))
    blended = Image.blend(img, fog, alpha=fog_strength)
    return blended.filter(ImageFilter.GaussianBlur(radius=rng.uniform(0.4, 1.6)))


def add_rain(img: Image.Image, rng: random.Random) -> Image.Image:
    width, height = img.size
    overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    line_count = int((width * height) / 18000)
    for _ in range(max(60, line_count)):
        x = rng.randint(0, width - 1)
        y = rng.randint(0, height - 1)
        length = rng.randint(10, 24)
        tilt = rng.randint(4, 11)
        x2 = min(width - 1, x + tilt)
        y2 = min(height - 1, y + length)
        alpha = rng.randint(45, 95)
        draw.line((x, y, x2, y2), fill=(210, 220, 235, alpha), width=1)
    return Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")


def add_glare(img: Image.Image, rng: random.Random) -> Image.Image:
    width, height = img.size
    overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    cx = rng.randint(0, width - 1)
    cy = rng.randint(0, int(height * 0.45))
    max_r = rng.randint(int(min(width, height) * 0.15), int(min(width, height) * 0.35))
    for radius in range(max_r, 0, -4):
        alpha = int(90 * (radius / max_r) ** 2)
        bbox = (cx - radius, cy - radius, cx + radius, cy + radius)
        draw.ellipse(bbox, fill=(255, 245, 220, alpha))
    return Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")


def add_reflection(img: Image.Image, rng: random.Random) -> Image.Image:
    width, height = img.size
    band_h = int(height * rng.uniform(0.22, 0.38))
    src = img.crop((0, height - band_h, width, height))
    ref = src.transpose(Image.FLIP_TOP_BOTTOM).filter(ImageFilter.GaussianBlur(radius=rng.uniform(1.0, 2.2)))
    alpha = int(255 * rng.uniform(0.12, 0.24))
    overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    overlay.paste(ref.convert("RGBA"), (0, height - band_h))
    mask = Image.new("L", (width, height), 0)
    mask_draw = ImageDraw.Draw(mask)
    mask_draw.rectangle((0, height - band_h, width, height), fill=alpha)
    overlay.putalpha(mask)
    return Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")


def photometric_adjust(img: Image.Image, rng: random.Random) -> Image.Image:
    out = img
    out = ImageEnhance.Brightness(out).enhance(rng.uniform(0.72, 1.32))
    out = ImageEnhance.Contrast(out).enhance(rng.uniform(0.78, 1.28))
    out = ImageEnhance.Color(out).enhance(rng.uniform(0.82, 1.20))
    return out


def apply_water_aug(img: Image.Image, rng: random.Random) -> tuple[Image.Image, str]:
    op = rng.choice(["fog", "rain", "glare", "reflection", "noise"])
    out = photometric_adjust(img, rng)
    if op == "fog":
        out = add_fog(out, rng)
    elif op == "rain":
        out = add_rain(out, rng)
    elif op == "glare":
        out = add_glare(out, rng)
    elif op == "reflection":
        out = add_reflection(out, rng)
    elif op == "noise":
        out = add_noise(out, rng)
    return out, op


def copy_base_split(src_images: Path, dst_images: Path, use_link: bool) -> list[Path]:
    src_list = image_files(src_images)
    for src_img in src_list:
        src_label = yolo_label_for(src_img)
        dst_img = dst_images / src_img.name
        dst_label = dst_images.parent / "labels" / f"{src_img.stem}.txt"
        copy_or_link(src_img, dst_img, use_link)
        if src_label.exists():
            copy_or_link(src_label, dst_label, use_link)
        else:
            dst_label.parent.mkdir(parents=True, exist_ok=True)
            dst_label.write_text("", encoding="utf-8")
    return src_list


def write_dataset_yaml(output_root: Path, names: dict | list) -> None:
    payload = {
        "train": "train/images",
        "val": "val/images",
        "test": "test/images",
        "names": names,
    }
    (output_root / "dataset.yaml").write_text(yaml.safe_dump(payload, allow_unicode=True, sort_keys=False), encoding="utf-8")


def main() -> None:
    args = parse_args()
    random.seed(args.seed)
    np.random.seed(args.seed)
    rng = random.Random(args.seed)

    data_path = Path(args.data).resolve()
    config = load_yaml(data_path)
    dataset_root = data_path.parent
    output_root = Path(args.output_root).resolve()

    if output_root.exists():
        if not args.force_overwrite:
            raise SystemExit(f"Output root already exists: {output_root}. Use --force-overwrite to replace.")
        shutil.rmtree(output_root)
    output_root.mkdir(parents=True, exist_ok=True)

    train_src = resolve_split(dataset_root, config["train"])
    val_src = resolve_split(dataset_root, config["val"])
    test_src = resolve_split(dataset_root, config["test"])

    train_dst = output_root / "train" / "images"
    val_dst = output_root / "val" / "images"
    test_dst = output_root / "test" / "images"

    train_base = copy_base_split(train_src, train_dst, args.link_original)
    val_base = copy_base_split(val_src, val_dst, args.link_original)
    test_base = copy_base_split(test_src, test_dst, args.link_original)

    total_base = len(train_base) + len(val_base) + len(test_base)
    need_extra = max(0, args.target_total_images - total_base)
    max_extra = len(train_base) * max(0, args.max_aug_per_source)
    if need_extra > max_extra:
        raise SystemExit(
            f"Requested extra {need_extra} images, but max available with max-aug-per-source is {max_extra}. "
            "Increase --max-aug-per-source or lower --target-total-images."
        )

    per_source = {p.stem: 0 for p in train_base}
    created_rows = []
    for aug_idx in range(need_extra):
        while True:
            src_img = rng.choice(train_base)
            if per_source[src_img.stem] < args.max_aug_per_source:
                per_source[src_img.stem] += 1
                break
        src_label = yolo_label_for(src_img)
        image = Image.open(src_img).convert("RGB")
        aug_image, aug_kind = apply_water_aug(image, rng)
        new_stem = f"{src_img.stem}__aug{per_source[src_img.stem]:02d}_{aug_idx:05d}_{aug_kind}"
        dst_img = train_dst / f"{new_stem}{src_img.suffix.lower()}"
        dst_label = train_dst.parent / "labels" / f"{new_stem}.txt"
        aug_image.save(dst_img, quality=95)
        if src_label.exists():
            shutil.copy2(src_label, dst_label)
        else:
            dst_label.write_text("", encoding="utf-8")
        created_rows.append(
            {
                "new_image": str(dst_img),
                "new_label": str(dst_label),
                "source_image": str(src_img),
                "source_label": str(src_label),
                "augmentation": aug_kind,
            }
        )

    write_dataset_yaml(output_root, config["names"])

    manifest_path = output_root / "augmentation_manifest.csv"
    with manifest_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(
            f, fieldnames=["new_image", "new_label", "source_image", "source_label", "augmentation"]
        )
        writer.writeheader()
        writer.writerows(created_rows)

    final_train = len(image_files(train_dst))
    final_total = final_train + len(val_base) + len(test_base)
    print(f"Base total images: {total_base}")
    print(f"Generated augmented train images: {len(created_rows)}")
    print(f"Final train images: {final_train}")
    print(f"Final total images: {final_total}")
    print(f"Dataset yaml: {output_root / 'dataset.yaml'}")
    print(f"Manifest: {manifest_path}")


if __name__ == "__main__":
    main()
