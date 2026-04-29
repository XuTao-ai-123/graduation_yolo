#!/usr/bin/env python3
"""Serve frontend pages and optional local inference API."""

from __future__ import annotations

import argparse
import csv
import json
import os
import re
import shutil
import socketserver
import subprocess
import sys
import tempfile
import time
import traceback
import webbrowser
from io import BytesIO
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler
from pathlib import Path
from typing import Any

os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SRC_ROOT = PROJECT_ROOT / "src"
for candidate in (PROJECT_ROOT, SRC_ROOT):
    candidate_str = str(candidate)
    if candidate_str not in sys.path:
        # Ensure pickle/unpickle of custom modules (e.g. attention.AttentionWrapper)
        # resolves to project code instead of similarly named site-packages.
        sys.path.insert(0, candidate_str)

try:  # noqa: F401
    import attention as _project_attention
except Exception:
    _project_attention = None

try:
    import numpy as np
except Exception:  # pragma: no cover - optional runtime dependency
    np = None

try:
    from PIL import Image
except Exception:  # pragma: no cover - optional runtime dependency
    Image = None

try:
    from ultralytics import YOLO
except Exception:  # pragma: no cover - optional runtime dependency
    YOLO = None

from experiment_registry import VISIBLE_MODEL_ORDER, VISIBLE_MODEL_PROFILES


DEFAULT_MODEL_NAME = "yolov8n_cbam_neck"
DEFAULT_FALLBACK_WEIGHTS = ""
DEFAULT_MODEL_ROOTS = (
    "models/core",
    "models/baselines",
    "models/ablation",
)
DEFAULT_SUMMARY_CANDIDATES = (
    "results/tables/experiment_summary.csv",
)
LOCAL_FFMPEG_CANDIDATES = (
    PROJECT_ROOT / "tools" / "ffmpeg" / "bin" / "ffmpeg.exe",
    PROJECT_ROOT / "tools" / "ffmpeg" / "ffmpeg.exe",
    PROJECT_ROOT / "tools" / "ffmpeg.exe",
)

MODEL_CATALOG = VISIBLE_MODEL_PROFILES


def find_ffmpeg() -> str:
    """Find ffmpeg from PATH or the project-local tools directory."""
    ffmpeg_path = shutil.which("ffmpeg")
    if ffmpeg_path:
        return ffmpeg_path
    for candidate in LOCAL_FFMPEG_CANDIDATES:
        if candidate.exists():
            return str(candidate)
    return ""


def ffmpeg_install_hint() -> str:
    if os.name == "nt":
        return (
            "Install project-local ffmpeg first: "
            r"PowerShell -ExecutionPolicy Bypass -File scripts\local\install_ffmpeg_windows.ps1"
        )
    return "Install ffmpeg first: apt-get update && apt-get install -y ffmpeg"


def clamp_float(raw: str, lo: float, hi: float, default: float) -> float:
    try:
        value = float(raw)
    except Exception:
        value = default
    return max(lo, min(hi, value))

def clamp_int(raw: str, lo: int, hi: int, default: int) -> int:
    try:
        value = int(raw)
    except Exception:
        value = default
    return max(lo, min(hi, value))


def parse_bool(raw: str | None, default: bool = False) -> bool:
    if raw is None:
        return default
    v = str(raw).strip().lower()
    if v in {"1", "true", "yes", "on", "y"}:
        return True
    if v in {"0", "false", "no", "off", "n"}:
        return False
    return default


class InferenceService:
    def __init__(
        self,
        repo_root: Path,
        *,
        forced_weights: str | None,
        fallback_weights: str | None,
        device: str,
        imgsz: int,
    ) -> None:
        self.repo_root = repo_root
        self.model_roots = [self.repo_root / rel for rel in DEFAULT_MODEL_ROOTS]
        self.outputs_dir = self.model_roots[0]
        self.summary_csv = self._resolve_summary_csv()
        self.forced_weights = forced_weights
        self.fallback_weights = fallback_weights
        self.device = device
        self.imgsz = imgsz
        self._models: dict[str, Any] = {}
        self._summary_metrics = self._load_summary_metrics()

        self._run_weight_map = {
            "yolov8n_base3": self.repo_root / "models/core/yolov8n_base3/weights/best.pt",
            "yolov8n_eca_neck3": self.repo_root / "models/core/yolov8n_eca_neck3/weights/best.pt",
            "yolov8n_ca_neck": self.repo_root / "models/core/yolov8n_ca_neck/weights/best.pt",
            "yolov8n_cbam_neck": self.repo_root / "models/core/yolov8n_cbam_neck/weights/best.pt",
            "yolov8n_cbam_neck_bifpn": self.repo_root / "models/core/yolov8n_cbam_neck_bifpn/weights/best.pt",
            "yolov8n_varifocal3": self.repo_root / "models/ablation/yolov8n_varifocal3/weights/best.pt",
            "yolov5s_baseline2": self.repo_root / "models/baselines/yolov5s_baseline2/weights/best.pt",
            "yolov8s_baseline2": self.repo_root / "models/baselines/yolov8s_baseline2/weights/best.pt",
        }
        self._refresh_run_weight_map()

    def _resolve_summary_csv(self) -> Path:
        for rel in DEFAULT_SUMMARY_CANDIDATES:
            candidate = self.repo_root / rel
            if candidate.exists():
                return candidate
        return self.repo_root / DEFAULT_SUMMARY_CANDIDATES[0]

    @staticmethod
    def _to_float(value: Any) -> float | None:
        try:
            return float(value)
        except Exception:
            return None

    def _load_summary_metrics(self) -> dict[str, dict[str, float | str]]:
        metrics: dict[str, dict[str, float | str]] = {}
        if not self.summary_csv.exists():
            return metrics

        try:
            # Support summaries written with or without UTF-8 BOM so the
            # frontend can always display experiment metrics.
            with self.summary_csv.open("r", encoding="utf-8-sig", newline="") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    run_name = str(row.get("run_name", "")).strip()
                    if not run_name:
                        continue
                    precision = self._to_float(row.get("precision", ""))
                    recall = self._to_float(row.get("recall", ""))
                    m50 = self._to_float(row.get("mAP50", ""))
                    m5095 = self._to_float(row.get("mAP50_95", ""))
                    time_seconds = self._to_float(row.get("time_seconds", ""))
                    notes = str(row.get("notes", "")).strip()
                    item: dict[str, float | str] = {}
                    if precision is not None:
                        item["precision"] = precision
                    if recall is not None:
                        item["recall"] = recall
                    if m50 is not None:
                        item["mAP50"] = m50
                    if m5095 is not None:
                        item["mAP50_95"] = m5095
                    if time_seconds is not None:
                        item["time_seconds"] = time_seconds
                    if notes:
                        item["notes"] = notes
                    if item:
                        metrics[run_name] = item
        except Exception:
            return metrics
        return metrics

    def _refresh_run_weight_map(self) -> None:
        for root in self.model_roots:
            if not root.exists():
                continue
            for best in root.glob("*/weights/best.pt"):
                run_name = best.parent.parent.name
                self._run_weight_map.setdefault(run_name, best)

    def _pick_existing_path(self, raw: str | None) -> Path | None:
        if not raw:
            return None
        raw = str(raw).strip()
        if not raw:
            return None

        p = Path(raw).expanduser()
        candidates = [p]
        if not p.is_absolute():
            candidates.append(self.repo_root / p)

        for candidate in candidates:
            try:
                resolved = candidate.resolve()
            except Exception:
                resolved = candidate
            if resolved.exists():
                return resolved
        return None

    def latest_best_path(self) -> Path | None:
        candidates: list[Path] = []
        for root in self.model_roots:
            if not root.exists():
                continue
            candidates.extend(p for p in root.glob("*/weights/best.pt") if p.exists())
        if not candidates:
            return None
        candidates.sort(key=lambda p: p.stat().st_mtime, reverse=True)
        return candidates[0]

    def list_models(self) -> list[dict[str, Any]]:
        self._refresh_run_weight_map()
        names = list(VISIBLE_MODEL_ORDER)
        entries: list[dict[str, Any]] = []
        for name in names:
            mapped = self._run_weight_map.get(name)
            exists = bool(mapped and mapped.exists())
            metrics = self._summary_metrics.get(name, {})
            profile = MODEL_CATALOG.get(name, {})
            entries.append(
                {
                    "name": name,
                    "exists": exists,
                    "weight_path": str(mapped.resolve()) if (mapped and exists) else "",
                    "tier": str(profile.get("tier", "custom")),
                    "scenario_zh": str(profile.get("scenario_zh", "")),
                    "scenario_en": str(profile.get("scenario_en", "")),
                    "rank": int(profile.get("rank", 999)),
                    "precision": metrics.get("precision"),
                    "recall": metrics.get("recall"),
                    "mAP50": metrics.get("mAP50"),
                    "mAP50_95": metrics.get("mAP50_95"),
                    "time_seconds": metrics.get("time_seconds"),
                    "notes": metrics.get("notes", ""),
                }
            )
        entries.sort(key=lambda item: (int(item["rank"]), item["name"]))
        return entries

    def runtime_meta(self) -> dict[str, Any]:
        latest = self.latest_best_path()
        return {
            "repo_root": str(self.repo_root),
            "cwd": str(Path.cwd()),
            "latest_best": str(latest.resolve()) if latest else "",
            "forced_weights": self.forced_weights or "",
            "fallback_weights": self.fallback_weights or "",
            "models": self.list_models(),
        }

    def resolve_weights(
        self, model_name: str, *, weights_override: str | None = None
    ) -> tuple[str, bool]:
        self._refresh_run_weight_map()

        # 0) Request-time override from frontend.
        override_path = self._pick_existing_path(weights_override)
        if override_path is not None:
            return str(override_path), False
        if weights_override:
            raw = str(weights_override).strip()
            if "/" not in raw and "\\" not in raw and raw.endswith(".pt"):
                return raw, False
            raise FileNotFoundError(f"weights_override not found: {raw}")

        # 1) Run-name-to-local-weights mapping.
        mapped = self._run_weight_map.get(model_name)
        if mapped and mapped.exists():
            return str(mapped.resolve()), False

        # 1.5) Latest best.pt shortcut.
        if model_name.strip().lower() in {"latest", "latest_best", "__latest__"}:
            latest = self.latest_best_path()
            if latest is not None:
                return str(latest.resolve()), False

        # 2) Explicit command override as default fallback.
        #    This keeps --weights useful, while allowing UI model selection
        #    to work when a mapped run model is explicitly selected.
        if self.forced_weights:
            forced = self.forced_weights.strip()
            forced_path = self._pick_existing_path(forced)
            if forced_path is not None:
                return str(forced_path), False
            # Allow model aliases like "yolov8n.pt".
            return forced, False

        # 3) Fallback model alias or path.
        if self.fallback_weights:
            fallback = self.fallback_weights.strip()
            fallback_path = self._pick_existing_path(fallback)
            if fallback_path is not None:
                return str(fallback_path), True
            return fallback, True

        latest = self.latest_best_path()
        available = [item["name"] for item in self.list_models() if item.get("exists")]
        raise FileNotFoundError(
            "No available weights for "
            f"model='{model_name}'. latest_best='{latest or ''}'. "
            f"available_models={available[:12]}"
        )

    def get_model(self, weights: str) -> Any:
        model = self._models.get(weights)
        if model is not None:
            return model
        model = YOLO(weights)
        self._models[weights] = model
        return model

    def _class_name(self, names: Any, cls_id: int) -> str:
        if isinstance(names, dict):
            return str(names.get(cls_id, cls_id))
        if isinstance(names, (list, tuple)) and 0 <= cls_id < len(names):
            return str(names[cls_id])
        return str(cls_id)

    @staticmethod
    def _compute_iou(box_a: dict[str, Any], box_b: dict[str, Any]) -> float:
        x1 = max(float(box_a["x1"]), float(box_b["x1"]))
        y1 = max(float(box_a["y1"]), float(box_b["y1"]))
        x2 = min(float(box_a["x2"]), float(box_b["x2"]))
        y2 = min(float(box_a["y2"]), float(box_b["y2"]))
        inter_w = max(0.0, x2 - x1)
        inter_h = max(0.0, y2 - y1)
        inter = inter_w * inter_h
        if inter <= 0:
            return 0.0

        area_a = max(0.0, float(box_a["x2"]) - float(box_a["x1"])) * max(
            0.0, float(box_a["y2"]) - float(box_a["y1"])
        )
        area_b = max(0.0, float(box_b["x2"]) - float(box_b["x1"])) * max(
            0.0, float(box_b["y2"]) - float(box_b["y1"])
        )
        union = area_a + area_b - inter
        if union <= 0:
            return 0.0
        return inter / union

    def _classwise_nms(
        self, detections: list[dict[str, Any]], *, iou_thr: float, max_det: int
    ) -> list[dict[str, Any]]:
        if not detections:
            return []

        merged: list[dict[str, Any]] = []
        by_class: dict[str, list[dict[str, Any]]] = {}
        for det in detections:
            cls_name = str(det["cls"])
            by_class.setdefault(cls_name, []).append(det)

        for cls_name, cls_dets in by_class.items():
            _ = cls_name
            pending = sorted(cls_dets, key=lambda item: float(item["conf"]), reverse=True)
            kept: list[dict[str, Any]] = []
            while pending:
                top = pending.pop(0)
                kept.append(top)
                pending = [
                    cand
                    for cand in pending
                    if self._compute_iou(top, cand) < iou_thr
                ]
            merged.extend(kept)

        merged.sort(key=lambda item: float(item["conf"]), reverse=True)
        return merged[:max_det]

    def _build_filter_policy(
        self,
        *,
        conf: float,
        min_area: int,
        orig_w: int,
        orig_h: int,
        detect_mode: str,
        source_mode: str,
        anti_fp: bool,
    ) -> dict[str, Any]:
        mode = detect_mode if detect_mode in {"fast", "robust", "full"} else "robust"
        source = source_mode if source_mode in {"image", "video", "webcam"} else "image"
        frame_area = max(1, int(orig_w) * int(orig_h))
        conf_floor = max(0.0, float(conf))
        dynamic_min_area = 0
        single_det_min_conf = 0.0
        single_det_small_area_ratio = 0.0
        single_det_small_bonus = 0.0

        if anti_fp and mode in {"robust", "full"}:
            conf_floor = max(conf_floor, 0.18 if mode == "robust" else 0.24)
            if source in {"video", "webcam"}:
                conf_floor = min(0.98, conf_floor + (0.00 if mode == "robust" else 0.02))
            ratio = 0.00002 if mode == "robust" else 0.00005
            dynamic_min_area = int(round(frame_area * ratio))
            if source == "image":
                single_det_min_conf = 0.62 if mode == "robust" else 0.68
                single_det_small_area_ratio = 0.0012 if mode == "robust" else 0.0015
                single_det_small_bonus = 0.05
            else:
                single_det_min_conf = 0.56 if mode == "robust" else 0.62
                single_det_small_area_ratio = 0.0008 if mode == "robust" else 0.0010
                single_det_small_bonus = 0.04

        min_area_used = max(max(0, int(min_area)), dynamic_min_area)
        return {
            "mode": mode,
            "source": source,
            "anti_fp": bool(anti_fp),
            "frame_area": int(frame_area),
            "conf_floor": round(float(conf_floor), 4),
            "min_area_used": int(min_area_used),
            "single_det_min_conf": round(float(single_det_min_conf), 4),
            "single_det_small_area_ratio": round(float(single_det_small_area_ratio), 6),
            "single_det_small_bonus": round(float(single_det_small_bonus), 4),
        }

    def _apply_post_filter(
        self,
        detections: list[dict[str, Any]],
        *,
        max_det: int,
        policy: dict[str, Any],
    ) -> tuple[list[dict[str, Any]], dict[str, Any]]:
        if not detections:
            return [], {"before": 0, "after": 0, "removed": 0}

        conf_floor = float(policy.get("conf_floor", 0.0))
        min_area = max(0, int(policy.get("min_area_used", 0)))
        mode = str(policy.get("mode", "robust"))
        source = str(policy.get("source", "image"))
        anti_fp = bool(policy.get("anti_fp", False))
        frame_area = max(1.0, float(policy.get("frame_area", 1)))
        single_det_min_conf = float(policy.get("single_det_min_conf", 0.0))
        single_det_small_area_ratio = float(
            policy.get("single_det_small_area_ratio", 0.0)
        )
        single_det_small_bonus = float(policy.get("single_det_small_bonus", 0.0))

        filtered: list[dict[str, Any]] = []
        for det in detections:
            x1 = float(det.get("x1", 0.0))
            y1 = float(det.get("y1", 0.0))
            x2 = float(det.get("x2", 0.0))
            y2 = float(det.get("y2", 0.0))
            w = max(0.0, x2 - x1)
            h = max(0.0, y2 - y1)
            area = w * h
            if area < float(min_area):
                continue
            if w <= 0.0 or h <= 0.0:
                continue

            # Remove geometry outliers that are common in water-surface false positives.
            aspect = w / max(1e-6, h)
            if anti_fp and mode in {"robust", "full"}:
                if aspect < 0.04 or aspect > 20.0:
                    continue

            cls_name = str(det.get("cls", "")).strip().lower()
            cls_bonus = 0.0
            if anti_fp and mode in {"robust", "full"} and source in {"video", "webcam"}:
                if cls_name in {"buoy", "person"}:
                    cls_bonus = 0.0 if mode == "robust" else 0.02
                elif cls_name == "dock":
                    cls_bonus = 0.0 if mode == "robust" else 0.01
            conf_needed = min(0.98, conf_floor + cls_bonus)
            if float(det.get("conf", 0.0)) < conf_needed:
                continue

            filtered.append(det)

        filtered.sort(key=lambda item: float(item.get("conf", 0.0)), reverse=True)
        if max_det > 0:
            filtered = filtered[:max_det]

        single_det_guard_removed = 0
        single_det_guard_threshold = 0.0
        if anti_fp and mode in {"robust", "full"} and len(filtered) == 1:
            only = filtered[0]
            cls_name = str(only.get("cls", "")).strip().lower()
            area = max(0.0, float(only.get("x2", 0.0)) - float(only.get("x1", 0.0))) * max(
                0.0, float(only.get("y2", 0.0)) - float(only.get("y1", 0.0))
            )
            area_ratio = area / frame_area

            required_conf = max(conf_floor, single_det_min_conf)
            if cls_name in {"ship", "boat"}:
                required_conf += 0.04 if source == "image" else 0.03
            elif cls_name == "dock":
                required_conf += 0.02

            if 0.0 < area_ratio < single_det_small_area_ratio:
                required_conf += single_det_small_bonus

            required_conf = min(0.98, required_conf)
            single_det_guard_threshold = round(required_conf, 4)
            if float(only.get("conf", 0.0)) < required_conf:
                filtered = []
                single_det_guard_removed = 1

        before = len(detections)
        after = len(filtered)
        return filtered, {
            "before": before,
            "after": after,
            "removed": max(0, before - after),
            "single_det_guard_removed": single_det_guard_removed,
            "single_det_guard_threshold": single_det_guard_threshold,
        }

    @staticmethod
    def _tile_starts(total: int, tile_size: int, stride: int) -> list[int]:
        if total <= tile_size:
            return [0]
        starts = list(range(0, total - tile_size + 1, stride))
        tail = total - tile_size
        if starts[-1] != tail:
            starts.append(tail)
        return starts

    def infer(
        self,
        image_bytes: bytes,
        *,
        filename: str,
        model_name: str,
        weights_override: str | None = None,
        conf: float,
        iou: float,
        max_det: int,
        imgsz_override: int | None = None,
        tile_size: int = 0,
        tile_overlap: float = 0.25,
        min_area: int = 0,
        source_mode: str = "image",
        detect_mode: str = "robust",
        anti_fp: bool = True,
    ) -> dict[str, Any]:
        suffix = Path(filename or "upload.jpg").suffix or ".jpg"
        with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
            tmp.write(image_bytes)
            temp_path = Path(tmp.name)

        weights = ""
        used_fallback = False
        try:
            weights, used_fallback = self.resolve_weights(model_name, weights_override=weights_override)
            model = self.get_model(weights)

            t0 = time.perf_counter()
            runtime_imgsz = imgsz_override if imgsz_override is not None else self.imgsz
            detections: list[dict[str, Any]] = []
            orig_w = 0
            orig_h = 0
            tile_count = 1

            if tile_size > 0:
                if Image is None or np is None:
                    raise RuntimeError("Tile inference requires pillow and numpy packages.")
                image = Image.open(BytesIO(image_bytes)).convert("RGB")
                orig_w, orig_h = image.size
                tile_px = max(128, int(tile_size))
                overlap = max(0.0, min(0.9, float(tile_overlap)))
                stride = max(64, int(tile_px * (1.0 - overlap)))
                xs = self._tile_starts(orig_w, tile_px, stride)
                ys = self._tile_starts(orig_h, tile_px, stride)
                tile_count = len(xs) * len(ys)

                for oy in ys:
                    for ox in xs:
                        x2 = min(orig_w, ox + tile_px)
                        y2 = min(orig_h, oy + tile_px)
                        crop = image.crop((ox, oy, x2, y2))
                        crop_np = np.ascontiguousarray(np.asarray(crop))

                        tile_results = model.predict(
                            source=crop_np,
                            imgsz=runtime_imgsz,
                            conf=conf,
                            iou=iou,
                            max_det=max_det,
                            device=self.device,
                            verbose=False,
                            save=False,
                        )

                        if not tile_results:
                            continue

                        tile_result = tile_results[0]
                        boxes = tile_result.boxes
                        names = getattr(tile_result, "names", {})
                        if boxes is None:
                            continue

                        for box in boxes:
                            xyxy = box.xyxy[0].tolist()
                            cls_id = int(box.cls[0].item())
                            score = float(box.conf[0].item())
                            detections.append(
                                {
                                    "cls": self._class_name(names, cls_id),
                                    "conf": round(score, 6),
                                    "x1": float(xyxy[0]) + ox,
                                    "y1": float(xyxy[1]) + oy,
                                    "x2": float(xyxy[2]) + ox,
                                    "y2": float(xyxy[3]) + oy,
                                }
                            )

                detections = self._classwise_nms(detections, iou_thr=iou, max_det=max_det)
            else:
                results = model.predict(
                    source=str(temp_path),
                    imgsz=runtime_imgsz,
                    conf=conf,
                    iou=iou,
                    max_det=max_det,
                    device=self.device,
                    verbose=False,
                    save=False,
                )
                if results:
                    result = results[0]
                    orig_h, orig_w = map(int, result.orig_shape)
                    boxes = result.boxes
                    names = getattr(result, "names", {})

                    if boxes is not None:
                        for box in boxes:
                            xyxy = box.xyxy[0].tolist()
                            cls_id = int(box.cls[0].item())
                            score = float(box.conf[0].item())
                            detections.append(
                                {
                                    "cls": self._class_name(names, cls_id),
                                    "conf": round(score, 6),
                                    "x1": float(xyxy[0]),
                                    "y1": float(xyxy[1]),
                                    "x2": float(xyxy[2]),
                                    "y2": float(xyxy[3]),
                                }
                            )
                else:
                    orig_w = 0
                    orig_h = 0

            policy = self._build_filter_policy(
                conf=conf,
                min_area=min_area,
                orig_w=orig_w,
                orig_h=orig_h,
                detect_mode=detect_mode,
                source_mode=source_mode,
                anti_fp=anti_fp,
            )
            detections, filter_meta = self._apply_post_filter(
                detections,
                max_det=max_det,
                policy=policy,
            )
            latency_ms = int(round((time.perf_counter() - t0) * 1000))

            return {
                "ok": True,
                "detections": detections,
                "latency_ms": latency_ms,
                "orig_w": orig_w,
                "orig_h": orig_h,
                "model_name": model_name,
                "weights_override": (weights_override or "").strip(),
                "weights_used": weights,
                "used_fallback": used_fallback,
                "imgsz_used": runtime_imgsz,
                "max_det_used": max_det,
                "tile_size_used": tile_size,
                "tile_overlap_used": round(tile_overlap, 3),
                "tile_count": tile_count,
                "post_filter": {
                    **policy,
                    **filter_meta,
                },
                "message": "Inference succeeded.",
            }
        finally:
            try:
                temp_path.unlink(missing_ok=True)
            except Exception:
                pass


def extract_boundary(content_type: str) -> bytes:
    match = re.search(r'boundary=(?:"([^"]+)"|([^;]+))', content_type)
    if not match:
        raise ValueError("Missing multipart boundary.")
    boundary = match.group(1) or match.group(2) or ""
    boundary = boundary.strip()
    if not boundary:
        raise ValueError("Empty multipart boundary.")
    return boundary.encode("utf-8")


def parse_multipart_form_data(content_type: str, body: bytes) -> dict[str, dict[str, Any]]:
    boundary = extract_boundary(content_type)
    marker = b"--" + boundary
    sections = body.split(marker)
    form: dict[str, dict[str, Any]] = {}

    for section in sections:
        chunk = section.strip()
        if not chunk or chunk == b"--":
            continue
        if chunk.endswith(b"--"):
            chunk = chunk[:-2]
        chunk = chunk.lstrip(b"\r\n")

        header_blob, sep, data = chunk.partition(b"\r\n\r\n")
        if not sep:
            continue

        headers: dict[str, str] = {}
        for line in header_blob.decode("utf-8", errors="ignore").split("\r\n"):
            if ":" not in line:
                continue
            key, value = line.split(":", 1)
            headers[key.strip().lower()] = value.strip()

        disposition = headers.get("content-disposition", "")
        name_match = re.search(r'name="([^"]+)"', disposition)
        if not name_match:
            continue
        field_name = name_match.group(1)
        filename_match = re.search(r'filename="([^"]*)"', disposition)

        if data.endswith(b"\r\n"):
            data = data[:-2]

        if filename_match:
            form[field_name] = {
                "filename": filename_match.group(1),
                "content": data,
            }
        else:
            form[field_name] = {
                "value": data.decode("utf-8", errors="ignore"),
            }

    return form


class DemoRequestHandler(SimpleHTTPRequestHandler):
    infer_service: InferenceService | None = None

    def _send_json(self, payload: dict[str, Any], status: int = HTTPStatus.OK) -> None:
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def _send_bytes(
        self,
        payload: bytes,
        *,
        content_type: str,
        status: int = HTTPStatus.OK,
        filename: str | None = None,
        extra_headers: dict[str, str] | None = None,
    ) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(payload)))
        if filename:
            safe_name = filename.replace('"', "")
            self.send_header("Content-Disposition", f'inline; filename="{safe_name}"')
        if extra_headers:
            for k, v in extra_headers.items():
                self.send_header(k, v)
        self.end_headers()
        self.wfile.write(payload)

    def _read_multipart_form(self) -> dict[str, dict[str, Any]]:
        content_type = self.headers.get("Content-Type", "")
        if "multipart/form-data" not in content_type:
            raise ValueError("Content-Type must be multipart/form-data.")
        content_length = int(self.headers.get("Content-Length", "0"))
        if content_length <= 0:
            raise ValueError("Empty request body.")
        body = self.rfile.read(content_length)
        return parse_multipart_form_data(content_type, body)

    def _handle_video_transcode(self) -> None:
        try:
            form = self._read_multipart_form()
            file_item = form.get("video") or form.get("file")
            if not file_item:
                self._send_json({"ok": False, "error": "Missing field: video"}, status=400)
                return

            video_bytes = file_item.get("content", b"")
            if not video_bytes:
                self._send_json({"ok": False, "error": "Invalid video payload."}, status=400)
                return

            filename = str(file_item.get("filename") or "input.avi")
            ext = Path(filename).suffix.lower() or ".avi"
            ffmpeg_bin = find_ffmpeg()
            if not ffmpeg_bin:
                self._send_json(
                    {
                        "ok": False,
                        "error": "ffmpeg is not installed or not found.",
                        "detail": ffmpeg_install_hint(),
                    },
                    status=500,
                )
                return

            started = time.time()
            with tempfile.TemporaryDirectory(prefix="video_transcode_") as tmp_dir:
                workdir = Path(tmp_dir)
                src = workdir / f"input{ext}"
                dst_name = f"{Path(filename).stem}_h264.mp4"
                dst = workdir / dst_name
                src.write_bytes(video_bytes)

                cmd = [
                    ffmpeg_bin,
                    "-y",
                    "-i",
                    str(src),
                    "-c:v",
                    "libx264",
                    "-preset",
                    "veryfast",
                    "-crf",
                    "23",
                    "-pix_fmt",
                    "yuv420p",
                    "-movflags",
                    "+faststart",
                    "-an",
                    str(dst),
                ]
                proc = subprocess.run(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                    check=False,
                )

                if proc.returncode != 0 or not dst.exists() or dst.stat().st_size <= 0:
                    stderr_tail = "\n".join((proc.stderr or "").splitlines()[-8:])
                    self._send_json(
                        {
                            "ok": False,
                            "error": "ffmpeg transcode failed.",
                            "detail": stderr_tail,
                        },
                        status=500,
                    )
                    return

                out_bytes = dst.read_bytes()
                cost_ms = int((time.time() - started) * 1000)
                self._send_bytes(
                    out_bytes,
                    content_type="video/mp4",
                    filename=dst_name,
                    status=200,
                    extra_headers={
                        "X-Transcoded-Filename": dst_name,
                        "X-Transcode-Duration-Ms": str(cost_ms),
                    },
                )
        except Exception as exc:  # pragma: no cover - runtime handling
            self._send_json(
                {
                    "ok": False,
                    "error": str(exc),
                    "traceback": traceback.format_exc(limit=4),
                },
                status=500,
            )

    def do_GET(self) -> None:  # noqa: N802
        clean_path = self.path.split("?", 1)[0]
        if clean_path in {"/", "/showcase.html"}:
            self.send_response(HTTPStatus.FOUND)
            self.send_header("Location", "/index.html")
            self.end_headers()
            return

        if self.path.startswith("/api/health"):
            enabled = self.infer_service is not None
            meta: dict[str, Any] = self.infer_service.runtime_meta() if self.infer_service else {}
            ffmpeg_path = find_ffmpeg()
            self._send_json(
                {
                    "ok": True,
                    "infer_available": enabled,
                    "ffmpeg_available": bool(ffmpeg_path),
                    "ffmpeg_path": ffmpeg_path,
                    **meta,
                    "message": (
                        "Real inference API ready."
                        if enabled
                        else "Infer API disabled, frontend cannot run inference."
                    ),
                }
            )
            return
        super().do_GET()

    def do_POST(self) -> None:  # noqa: N802
        clean_path = self.path.split("?", 1)[0]

        if clean_path == "/api/transcode_video":
            self._handle_video_transcode()
            return

        if clean_path != "/api/infer":
            self._send_json({"ok": False, "error": f"Unknown endpoint: {self.path}"}, status=404)
            return

        if self.infer_service is None:
            self._send_json(
                {
                    "ok": False,
                    "error": "Infer API is disabled. Restart with --infer.",
                },
                status=503,
            )
            return

        try:
            form = self._read_multipart_form()

            if "image" not in form:
                self._send_json({"ok": False, "error": "Missing field: image"}, status=400)
                return

            file_item = form["image"]
            image_bytes = file_item.get("content", b"")
            if not image_bytes:
                self._send_json({"ok": False, "error": "Invalid image payload."}, status=400)
                return

            filename = file_item.get("filename") or "upload.jpg"
            model_name = (form.get("model", {}).get("value") or DEFAULT_MODEL_NAME).strip()
            conf = clamp_float(form.get("conf", {}).get("value", "0.25"), 0.01, 0.99, 0.25)
            iou = clamp_float(form.get("iou", {}).get("value", "0.45"), 0.01, 0.99, 0.45)
            max_det = clamp_int(form.get("max_det", {}).get("value", "30"), 1, 300, 30)
            imgsz_runtime = clamp_int(form.get("imgsz", {}).get("value", "0"), 0, 1920, 0)
            imgsz_override = imgsz_runtime if imgsz_runtime > 0 else None
            tile_size = clamp_int(form.get("tile_size", {}).get("value", "0"), 0, 2048, 0)
            tile_overlap = clamp_float(form.get("tile_overlap", {}).get("value", "0.25"), 0.0, 0.9, 0.25)
            min_area = clamp_int(form.get("min_area", {}).get("value", "0"), 0, 50_000_000, 0)
            source_mode = (form.get("source_mode", {}).get("value", "image") or "image").strip().lower()
            detect_mode = (form.get("detect_mode", {}).get("value", "robust") or "robust").strip().lower()
            anti_fp = parse_bool(form.get("anti_fp", {}).get("value"), default=True)
            weights_override = (form.get("weights_override", {}).get("value") or "").strip() or None

            result = self.infer_service.infer(
                image_bytes,
                filename=filename,
                model_name=model_name,
                weights_override=weights_override,
                conf=conf,
                iou=iou,
                max_det=max_det,
                imgsz_override=imgsz_override,
                tile_size=tile_size,
                tile_overlap=tile_overlap,
                min_area=min_area,
                source_mode=source_mode,
                detect_mode=detect_mode,
                anti_fp=anti_fp,
            )
            self._send_json(result, status=200)
        except Exception as exc:  # pragma: no cover - runtime handling
            self._send_json(
                {
                    "ok": False,
                    "error": str(exc),
                    "traceback": traceback.format_exc(limit=4),
                },
                status=500,
            )


class ReuseThreadingTCPServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Serve frontend demo locally.")
    parser.add_argument("--host", default="127.0.0.1", help="Bind host, default: 127.0.0.1")
    parser.add_argument("--port", type=int, default=8090, help="Bind port, default: 8090")
    parser.add_argument("--open", action="store_true", help="Open browser automatically")

    parser.add_argument("--infer", action="store_true", help="Enable /api/infer endpoint")
    parser.add_argument(
        "--weights",
        type=str,
        default="",
        help="Optional explicit weights path or model alias (e.g. yolov8n.pt).",
    )
    parser.add_argument(
        "--fallback-weights",
        type=str,
        default=DEFAULT_FALLBACK_WEIGHTS,
        help="Fallback weights when run-specific best.pt is unavailable. Default disabled.",
    )
    parser.add_argument("--device", type=str, default="cpu", help="Inference device, default: cpu")
    parser.add_argument("--imgsz", type=int, default=640, help="Inference image size, default: 640")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    frontend_dir = Path(__file__).resolve().parent
    repo_root = frontend_dir.parent
    os.chdir(frontend_dir)

    infer_service = None
    if args.infer:
        if YOLO is None:
            print("[frontend] --infer requested but ultralytics is not available.")
            print("[frontend] install dependencies first, inference remains unavailable.")
        else:
            forced_weights = args.weights.strip() or None
            fallback_weights = args.fallback_weights.strip() or None
            infer_service = InferenceService(
                repo_root,
                forced_weights=forced_weights,
                fallback_weights=fallback_weights,
                device=args.device,
                imgsz=args.imgsz,
            )

    DemoRequestHandler.infer_service = infer_service

    with ReuseThreadingTCPServer((args.host, args.port), DemoRequestHandler) as httpd:
        print(f"[frontend] serving directory: {frontend_dir}")
        print(f"[frontend] url: http://{args.host}:{args.port}/index.html")
        if infer_service is not None:
            print(f"[frontend] infer api: ENABLED  /api/infer  (device={args.device}, imgsz={args.imgsz})")
        else:
            print("[frontend] infer api: DISABLED (frontend is preview-only)")
        print("[frontend] press Ctrl+C to stop")
        if args.open:
            webbrowser.open(f"http://{args.host}:{args.port}/index.html")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n[frontend] server stopped")


if __name__ == "__main__":
    main()
