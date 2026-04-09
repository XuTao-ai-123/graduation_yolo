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
        getattr(getattr(getattr(layer, "cv1", None), "conv", None), "out_channels", None),
        getattr(layer, "out_channels", None),
    ]
    for channels in candidates:
        if isinstance(channels, int) and channels > 0:
            return channels
    raise ValueError(f"Cannot infer output channels for layer type {type(layer).__name__}")


def _get_detection_layers(model_like) -> Sequence[nn.Module]:
    if hasattr(model_like, "model") and hasattr(model_like.model, "model"):
        return model_like.model.model
    if hasattr(model_like, "model"):
        return model_like.model
    raise TypeError("Expected a YOLO object or Ultralytics detection model.")


def _build_attention_block(variant: str, channels: int) -> tuple[nn.Module, str]:
    module_kind = ATTENTION_MODULES.get(variant)
    if module_kind == "eca":
        return ECABlock(channels), "eca"
    if module_kind == "ca":
        return CABlock(channels), "ca"
    if module_kind == "cbam":
        return CBAMBlock(channels), "cbam"
    raise ValueError(f"Unsupported attention variant: {variant}")


def apply_attention_variant(model_like, variant: str = "none", layers_spec: str = "") -> list[int]:
    if variant == "none":
        return []

    layers = _get_detection_layers(model_like)
    target_layers = parse_attention_layers(variant, layers_spec)
    applied_layers: list[int] = []

    for layer_idx in target_layers:
        if layer_idx < 0 or layer_idx >= len(layers):
            raise IndexError(f"Layer index {layer_idx} is out of range for this model.")

        current_layer = layers[layer_idx]
        if isinstance(current_layer, AttentionWrapper):
            continue

        out_channels = _resolve_output_channels(current_layer)
        attention_block, tag = _build_attention_block(variant, out_channels)
        layers[layer_idx] = AttentionWrapper(current_layer, attention_block, tag=tag)
        applied_layers.append(layer_idx)

    if hasattr(model_like, "model") and hasattr(model_like.model, "__dict__"):
        model_like.model.attention_variant = variant
        model_like.model.attention_layers = target_layers

    if applied_layers:
        print(f"[attention] Applied {variant} to layers: {applied_layers}")
    else:
        print(f"[attention] {variant} already present on target layers: {target_layers}")
    return target_layers
