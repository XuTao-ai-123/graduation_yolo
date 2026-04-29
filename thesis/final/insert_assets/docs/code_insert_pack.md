# 可插入论文的代码材料（基于现有项目源码）

## 代码4-1 注意力模块实现摘录

文件来源：`src/attention.py`

```python
import math
from typing import Sequence

import torch
import torch.nn as nn


ATTENTION_PRESETS: dict[str, list[int]] = {
    "none": [],
    # Neck-side C2f blocks are a good first ablation target because they
    # strengthen multi-scale fusion without heavily disturbing the backbone.
    "eca_neck": [12, 15, 18, 21],
    "eca_backbone_neck": [6, 8, 12, 15, 18, 21],
    "ca_neck": [12, 15, 18, 21],
    "ca_backbone_neck": [6, 8, 12, 15, 18, 21],
    "cbam_neck": [12, 15, 18, 21],
    "cbam_backbone_neck": [6, 8, 12, 15, 18, 21],
}
ATTENTION_CHOICES = tuple(ATTENTION_PRESETS.keys())
ATTENTION_MODULES: dict[str, str] = {
    "none": "none",
    "eca_neck": "eca",
    "eca_backbone_neck": "eca",
    "ca_neck": "ca",
    "ca_backbone_neck": "ca",
    "cbam_neck": "cbam",
    "cbam_backbone_neck": "cbam",
}


class ECABlock(nn.Module):
    """Efficient Channel Attention block."""

    def __init__(self, channels: int, gamma: int = 2, bias_term: int = 1):
        super().__init__()
        kernel_size = int(abs((math.log2(channels) + bias_term) / gamma))
        kernel_size = max(3, kernel_size if kernel_size % 2 else kernel_size + 1)
        self.avg_pool = nn.AdaptiveAvgPool2d(1)
        self.conv = nn.Conv1d(1, 1, kernel_size=kernel_size, padding=(kernel_size - 1) // 2, bias=False)
        self.activation = nn.Sigmoid()

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        y = self.avg_pool(x)
        y = self.conv(y.squeeze(-1).transpose(-1, -2))
        y = self.activation(y.transpose(-1, -2).unsqueeze(-1))
        return x * y.expand_as(x)


class CABlock(nn.Module):
    """Coordinate Attention block with lightweight directional pooling."""

    def __init__(self, channels: int, reduction: int = 32):
        super().__init__()
        hidden_channels = max(8, channels // reduction)
        self.reduce = nn.Conv2d(channels, hidden_channels, kernel_size=1, stride=1, padding=0, bias=False)
        self.bn = nn.BatchNorm2d(hidden_channels)
        self.act = nn.SiLU(inplace=True)
        self.expand_h = nn.Conv2d(hidden_channels, channels, kernel_size=1, stride=1, padding=0, bias=True)
        self.expand_w = nn.Conv2d(hidden_channels, channels, kernel_size=1, stride=1, padding=0, bias=True)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        identity = x
        _, _, height, width = x.shape
        pooled_h = x.mean(dim=3, keepdim=True)
        pooled_w = x.mean(dim=2, keepdim=True).permute(0, 1, 3, 2)

        y = torch.cat([pooled_h, pooled_w], dim=2)
        y = self.act(self.bn(self.reduce(y)))

        attn_h, attn_w = torch.split(y, [height, width], dim=2)
        attn_w = attn_w.permute(0, 1, 3, 2)
        attn_h = torch.sigmoid(self.expand_h(attn_h))
        attn_w = torch.sigmoid(self.expand_w(attn_w))
        return identity * attn_h * attn_w


class ChannelAttention(nn.Module):
    """Channel attention branch used by CBAM."""

    def __init__(self, channels: int, reduction: int = 16):
        super().__init__()
        hidden_channels = max(8, channels // reduction)
        self.avg_pool = nn.AdaptiveAvgPool2d(1)
        self.max_pool = nn.AdaptiveMaxPool2d(1)
        self.mlp = nn.Sequential(
            nn.Conv2d(channels, hidden_channels, kernel_size=1, bias=False),
            nn.ReLU(inplace=True),
            nn.Conv2d(hidden_channels, channels, kernel_size=1, bias=False),
        )
        self.activation = nn.Sigmoid()

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        avg_attention = self.mlp(self.avg_pool(x))
        max_attention = self.mlp(self.max_pool(x))
        return self.activation(avg_attention + max_attention)


class SpatialAttention(nn.Module):
    """Spatial attention branch used by CBAM."""

    def __init__(self, kernel_size: int = 7):
        super().__init__()
        padding = kernel_size // 2
        self.conv = nn.Conv2d(2, 1, kernel_size=kernel_size, padding=padding, bias=False)
        self.activation = nn.Sigmoid()

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        avg_map = x.mean(dim=1, keepdim=True)
        max_map, _ = x.max(dim=1, keepdim=True)
        attention = self.conv(torch.cat([avg_map, max_map], dim=1))
        return self.activation(attention)


class CBAMBlock(nn.Module):
    """Convolutional Block Attention Module."""

    def __init__(self, channels: int, reduction: int = 16, spatial_kernel_size: int = 7):
        super().__init__()
        self.channel_attention = ChannelAttention(channels, reduction=reduction)
        self.spatial_attention = SpatialAttention(kernel_size=spatial_kernel_size)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = x * self.channel_attention(x)
        x = x * self.spatial_attention(x)
        return x


class AttentionWrapper(nn.Module):
    """Wrap a feature extractor block with a post-attention module."""

    def __init__(self, layer: nn.Module, attention: nn.Module, tag: str):
        super().__init__()
        self.layer = layer
        self.attention = attention
        self.tag = tag
        for attr in ("i", "f", "np"):
            if hasattr(layer, attr):
                setattr(self, attr, getattr(layer, attr))
        self.type = f"{type(layer).__name__}+{tag}"

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.attention(self.layer(x))


def parse_attention_layers(variant: str, layers_spec: str = "") -> list[int]:
    if layers_spec.strip():
        return [int(item.strip()) for item in layers_spec.split(",") if item.strip()]
    if variant not in ATTENTION_PRESETS:
        raise ValueError(f"Unsupported attention variant: {variant}")
    return list(ATTENTION_PRESETS[variant])


def _resolve_output_channels(layer: nn.Module) -> int:
    candidates = [
        getattr(getattr(getattr(layer, "cv2", None), "conv", None), "out_channels", None),
        getattr(getattr(layer, "conv", None), "out_channels", None),
        getattr(getattr(getattr(layer, "cv1", None), "conv", None), "out_channels", 
```

## 代码4-2 BiFPN风格检测头融合摘录

文件来源：`src/neck.py`

```python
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
        layers[-1] = DetectFusionWrapper(detect_layer, BiFPNDetec
```

## 代码4-3 Varifocal分类损失切换摘录

文件来源：`src/losses.py`

```python
from __future__ import annotations

from typing import Any

import torch
import torch.nn as nn
from ultralytics.utils.loss import VarifocalLoss, v8DetectionLoss
from ultralytics.utils.tal import make_anchors


CLS_LOSS_CHOICES = ("bce", "varifocal")


class ProposalDetectionLoss(nn.Module, v8DetectionLoss):
    """YOLOv8 detection loss with switchable classification-loss variants."""

    def __init__(
        self,
        model,
        cls_loss: str = "bce",
        vfl_gamma: float = 2.0,
        vfl_alpha: float = 0.75,
        tal_topk: int = 10,
        tal_topk2: int | None = None,
    ):
        if cls_loss not in CLS_LOSS_CHOICES:
            raise ValueError(f"Unsupported classification loss variant: {cls_loss}")
        nn.Module.__init__(self)
        v8DetectionLoss.__init__(self, model, tal_topk=tal_topk, tal_topk2=tal_topk2)
        self.cls_loss = cls_loss
        self.vfl_gamma = float(vfl_gamma)
        self.vfl_alpha = float(vfl_alpha)
        self.varifocal_loss = (
            VarifocalLoss(gamma=self.vfl_gamma, alpha=self.vfl_alpha) if cls_loss == "varifocal" else None
        )

    def forward(
        self,
        preds: dict[str, torch.Tensor] | tuple[torch.Tensor, dict[str, torch.Tensor]],
        batch: dict[str, torch.Tensor],
    ) -> tuple[torch.Tensor, torch.Tensor]:
        return self.loss(self.parse_output(preds), batch)

    def _classification_loss(
        self,
        pred_scores: torch.Tensor,
        target_scores: torch.Tensor,
        target_scores_sum: torch.Tensor,
        dtype: torch.dtype,
    ) -> torch.Tensor:
        target_scores = target_scores.to(dtype)
        if self.varifocal_loss is None:
            return self.bce(pred_scores, target_scores).sum() / target_scores_sum

        # target_scores already carries task-aligned quality for the assigned class,
        # so a simple positive mask is the right label tensor for VFL.
        target_labels = target_scores.gt(0).to(dtype)
        return self.varifocal_loss(pred_scores, target_scores, target_labels) / target_scores_sum

    def get_assigned_targets_and_loss(self, preds: dict[str, torch.Tensor], batch: dict[str, Any]) -> tuple:
        """Calculate box/cls/dfl losses using the selected classification loss variant."""
        loss = torch.zeros(3, device=self.device)
        pred_distri, pred_scores = (
            preds["boxes"].permute(0, 2, 1).contiguous(),
            preds["scores"].permute(0, 2, 1).contiguous(),
        )
        anchor_points, stride_tensor = make_anchors(preds["feats"], self.stride, 0.5)

        dtype = pred_scores.dtype
        batch_size = pred_scores.shape[0]
        imgsz = torch.tensor(preds["feats"][0].shape[2:], device=self.device, dtype=dtype) * self.stride[0]

        targets = torch.cat((batch["batch_idx"].view(-1, 1), batch["cls"].view(-1, 1), batch["bboxes"]), 1)
        targets = self.preprocess(targets.to(self.device), batch_size, scale_tensor=imgsz[[1, 0, 1, 0]])
        gt_labels, gt_bboxes = targets.split((1, 4), 2)
        mask_gt = gt_bboxes.sum(2, keepdim=True).gt_(0.0)

        pred_bboxes = self.bbox_decode(anchor_points, pred_distri)

        _, target_bboxes, target_scores, fg_mask, target_gt_idx = self.assigner(
            pred_scores.detach().sigmoid(),
            (pred_bboxes.detach() * stride_tensor).type(gt_bboxes.dtype),
            anchor_points * stride_tensor,
            gt_labels,
            gt_bboxes,
            mask_gt,
        )

        target_scores_sum = max(target_scores.sum(), 1)
        loss[1] = self._classification_loss(pred_scores, target_scores, target_scores_sum, dtype)

        if fg_mask.sum():
            loss[0], loss[2] = self.bbox_loss(
                pred_distri,
                pred_bboxes,
                anchor_points,
                target_bboxes / stride_tensor,
                target_scores,
                target_scores_sum,
                fg_mask,
                imgsz,
                stride_tensor,
            )

        loss[0] *= self.hyp.box
        loss[1] *= self.hyp.cls
        loss[2] *= self.hyp.dfl
        return (
            (fg_mask, target_gt_idx, target_bboxes, anchor_points, stride_tensor),
            loss,
            loss.detach(),
        )


def build_detection_criterion(
    model,
    cls_loss: str = "bce",
    vfl_gamma: float = 2.0,
    vfl_alpha: float = 0.75,
) -> ProposalDetectionLoss:
    return ProposalDetectionLoss(model, cls_loss=cls_loss, vfl_gamma=vfl_gamma, vfl_alpha=vfl_alpha)

```
