import gc
import glob
import os
from pathlib import Path

import numpy as np
import yaml
from ultralytics.data.dataset import DATASET_CACHE_VERSION
from ultralytics.data.utils import (
    get_hash,
    img2label_paths,
    verify_image_label,
)


IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


def _normalize_split_values(split_value) -> list[str]:
    if isinstance(split_value, (list, tuple)):
        return [str(item) for item in split_value if str(item).strip()]
    if isinstance(split_value, str) and split_value.strip():
        return [split_value]
    return []


def _resolve_split_path(dataset_root: Path, split_value: str) -> Path:
    split_path = Path(split_value)
    if not split_path.is_absolute():
        split_path = dataset_root / split_value
    return split_path.resolve()


def _load_image_list(list_path: Path) -> list[str]:
    image_files: list[str] = []
    for raw_line in list_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        image_path = Path(line)
        if not image_path.is_absolute():
            image_path = (list_path.parent / image_path).resolve()
        if image_path.suffix.lower() in IMAGE_EXTS:
            image_files.append(str(image_path))
    return sorted(dict.fromkeys(image_files))


def _split_image_files(split_path: Path) -> list[str]:
    if split_path.is_file() and split_path.suffix.lower() == ".txt":
        return _load_image_list(split_path)
    files = glob.glob(str(split_path / "**" / "*.*"), recursive=True)
    return sorted(x.replace("/", os.sep) for x in files if Path(x).suffix.lower() in IMAGE_EXTS)


def _apply_fraction(image_files: list[str], fraction: float) -> list[str]:
    if fraction >= 1.0:
        return image_files
    return image_files[: round(len(image_files) * fraction)]


def _cache_path_from_images(image_files: list[str]) -> Path | None:
    if not image_files:
        return None
    label_files = img2label_paths(image_files)
    return Path(label_files[0]).parent.with_suffix(".cache")


def _cache_is_valid(cache_path: Path, image_files: list[str]) -> bool:
    try:
        gc.disable()
        with open(cache_path, "rb") as handle:
            cache = np.load(handle, allow_pickle=True).item()
        label_files = img2label_paths(image_files)
        return (
            cache["version"] == DATASET_CACHE_VERSION
            and cache["hash"] == get_hash(label_files + image_files)
        )
    except (FileNotFoundError, AssertionError, AttributeError, ModuleNotFoundError, KeyError):
        return False
    finally:
        gc.enable()
        gc.collect()


def _write_cache_file(cache_path: Path, payload: dict) -> None:
    payload["version"] = DATASET_CACHE_VERSION
    with open(cache_path, "wb") as handle:
        np.save(handle, payload)


def _rebuild_cache(image_files: list[str], num_classes: int, cache_path: Path) -> None:
    label_files = img2label_paths(image_files)
    labels = []
    nm = nf = ne = nc = 0
    msgs: list[str] = []

    for image_file, label_file in zip(image_files, label_files):
        result = verify_image_label((image_file, label_file, "", False, num_classes, 0, 0, False))
        im_file, lb, shape, segments, keypoints, nm_f, nf_f, ne_f, nc_f, msg = result
        nm += nm_f
        nf += nf_f
        ne += ne_f
        nc += nc_f

        if im_file:
            labels.append(
                {
                    "im_file": im_file,
                    "shape": shape,
                    "cls": lb[:, 0:1],
                    "bboxes": lb[:, 1:],
                    "segments": segments,
                    "keypoints": keypoints,
                    "normalized": True,
                    "bbox_format": "xywh",
                }
            )
        if msg:
            msgs.append(msg)

    payload = {
        "labels": labels,
        "hash": get_hash(label_files + image_files),
        "results": (nf, nm, ne, nc, len(image_files)),
        "msgs": msgs,
    }
    _write_cache_file(cache_path, payload)


def ensure_dataset_cache(data_yaml: str, train_fraction: float = 1.0) -> None:
    data_path = Path(data_yaml).resolve()
    config = yaml.safe_load(data_path.read_text(encoding="utf-8"))
    num_classes = len(config["names"])
    dataset_root = data_path.parent

    for split in ("train", "val", "test"):
        split_values = _normalize_split_values(config.get(split))
        if not split_values:
            continue

        image_files: list[str] = []
        uses_image_list = False
        for split_value in split_values:
            split_path = _resolve_split_path(dataset_root, split_value)
            if not split_path.exists():
                continue
            if split_path.is_file() and split_path.suffix.lower() == ".txt":
                uses_image_list = True
            image_files.extend(_split_image_files(split_path))

        image_files = sorted(dict.fromkeys(image_files))
        if split == "train":
            image_files = _apply_fraction(image_files, train_fraction)
        cache_path = _cache_path_from_images(image_files)
        if not cache_path:
            continue

        if _cache_is_valid(cache_path, image_files):
            print(f"[cache] {split}: using {cache_path}")
            continue

        if uses_image_list:
            print(f"[cache] {split}: rebuilding subset cache {cache_path}")
        else:
            print(f"[cache] {split}: rebuilding {cache_path}")
        _rebuild_cache(image_files, num_classes, cache_path)
