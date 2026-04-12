import os
from typing import Sequence

import torch
import torch.nn as nn
import torch.nn.functional as F
from ultralytics.nn.modules.conv import Conv


NECK_FUSION_PRESETS = {
    "none": None,
    # This is a BiFPN-style refinement adapter placed right before Detect.
    # It refines the three detection-scale features without rewriting the
    # whole YOLOv8 neck graph, which keeps experiments easier to control.
    "bifpn_detect": "bifpn_detect",
}
NECK_FUSION_CHOICES = tuple(NECK_FUSION_PRESETS.keys())


def _get_detection_layers(model_like) -> Sequence[nn.Module]:
    if hasattr(model_like, "model") and hasattr(model_like.model, "model"):
        return model_like.model.model
    if hasattr(model_like, "model"):
        return model_like.model
    raise TypeError("Expected a YOLO object or Ultralytics detection model.")


def _resize_like(x: torch.Tensor, target_hw: tuple[int, int]) -> torch.Tensor:
    if x.shape[-2:] == target_hw:
        return x
    export_onnx_safe = os.environ.get("YOLO_EXPORT_ONNX_SAFE", "0") == "1"
    if not export_onnx_safe and (x.shape[-2] > target_hw[0] or x.shape[-1] > target_hw[1]):
        return F.adaptive_max_pool2d(x, target_hw)
    # ONNX-safe fallback for export:
    # adaptive_max_pool2d with shape-driven output can fail symbolic export.
    # nearest resize keeps the graph exportable for both up/down sampling.
    return F.interpolate(x, size=target_hw, mode="nearest")


class WeightedResizeFusion(nn.Module):
    def __init__(self, input_channels: Sequence[int], output_channels: int):
        super().__init__()
        self.eps = 1e-4
        self.weights = nn.Parameter(torch.ones(len(input_channels), dtype=torch.float32))
        self.projections = nn.ModuleList(
            Conv(channels, output_channels, 1, 1) if channels != output_channels else nn.Identity()
            for channels in input_channels
        )
        self.refine = Conv(output_channels, output_channels, 3, 1)

    def forward(self, inputs: Sequence[torch.Tensor], target_hw: tuple[int, int]) -> torch.Tensor:
        normalized = F.relu(self.weights)
        normalized = normalized / (normalized.sum() + self.eps)
        fused = 0
        for weight, tensor, projection in zip(normalized, inputs, self.projections):
            projected = projection(tensor)
            projected = _resize_like(projected, target_hw)
            fused = fused + weight * projected
        return self.refine(fused)


class BiFPNDetectAdapter(nn.Module):
    """BiFPN-style feature refinement for the three YOLO detection scales."""

    def __init__(self, channels: Sequence[int]):
        super().__init__()
        if len(channels) != 3:
            raise ValueError(f"BiFPNDetectAdapter expects 3 feature maps, got {len(channels)}")
        c3, c4, c5 = channels
        self.p4_td = WeightedResizeFusion([c4, c5], c4)
        self.p3_out = WeightedResizeFusion([c3, c4], c3)
        self.p4_out = WeightedResizeFusion([c4, c4, c3], c4)
        self.p5_out = WeightedResizeFusion([c5, c4], c5)

    def forward(self, features: Sequence[torch.Tensor]) -> list[torch.Tensor]:
        p3, p4, p5 = features
        p4_td = self.p4_td([p4, p5], p4.shape[-2:])
        p3_out = self.p3_out([p3, p4_td], p3.shape[-2:])
        p4_out = self.p4_out([p4, p4_td, p3_out], p4.shape[-2:])
        p5_out = self.p5_out([p5, p4_out], p5.shape[-2:])
        return [p3_out, p4_out, p5_out]


class DetectFusionWrapper(nn.Module):
    def __init__(self, detect: nn.Module, fusion: nn.Module, tag: str):
        super().__init__()
        self.detect = detect
        self.fusion = fusion
        self.tag = tag
        for attr in ("i", "f", "np"):
            if hasattr(detect, attr):
                setattr(self, attr, getattr(detect, attr))
        self.type = f"{type(detect).__name__}+{tag}"

    def forward(self, x: Sequence[torch.Tensor]):
        return self.detect(self.fusion(list(x)))

    def __getattr__(self, name: str):
        try:
            return super().__getattr__(name)
        except AttributeError:
            detect = super().__getattr__("detect")
            return getattr(detect, name)


def _detect_input_channels(detect_layer: nn.Module) -> list[int]:
    if not hasattr(detect_layer, "cv2"):
        raise ValueError("Expected a Detect-like head with cv2 branches.")
    return [branch[0].conv.in_channels for branch in detect_layer.cv2]


def apply_neck_variant(model_like, variant: str = "none") -> str:
    if variant == "none":
        return variant
    if variant not in NECK_FUSION_PRESETS:
        raise ValueError(f"Unsupported neck fusion variant: {variant}")

    layers = _get_detection_layers(model_like)
    detect_layer = layers[-1]
    if isinstance(detect_layer, DetectFusionWrapper):
        print(f"[neck] {variant} already applied before Detect")
        return variant

    channels = _detect_input_channels(detect_layer)
    if variant == "bifpn_detect":
        layers[-1] = DetectFusionWrapper(detect_layer, BiFPNDetectAdapter(channels), tag=variant)
    else:  # pragma: no cover - guarded by choices above
        raise ValueError(f"Unsupported neck fusion variant: {variant}")

    if hasattr(model_like, "model") and hasattr(model_like.model, "__dict__"):
        model_like.model.neck_fusion = variant
    print(f"[neck] Applied {variant} before Detect")
    return variant
