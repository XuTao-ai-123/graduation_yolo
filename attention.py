import os
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path


os.environ.setdefault("PYTHONUTF8", "1")
if os.name == "nt":
    os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")

_SRC_ATTENTION = Path(__file__).resolve().parent / "src" / "attention.py"
_SPEC = spec_from_file_location("codex_attention_impl", _SRC_ATTENTION)
if _SPEC is None or _SPEC.loader is None:
    raise ImportError(f"Failed to load attention module from {_SRC_ATTENTION}")

_MODULE = module_from_spec(_SPEC)
_SPEC.loader.exec_module(_MODULE)

ATTENTION_PRESETS = _MODULE.ATTENTION_PRESETS
ATTENTION_CHOICES = _MODULE.ATTENTION_CHOICES
ATTENTION_MODULES = _MODULE.ATTENTION_MODULES
ECABlock = _MODULE.ECABlock
CABlock = _MODULE.CABlock
ChannelAttention = _MODULE.ChannelAttention
SpatialAttention = _MODULE.SpatialAttention
CBAMBlock = _MODULE.CBAMBlock
AttentionWrapper = _MODULE.AttentionWrapper
parse_attention_layers = _MODULE.parse_attention_layers
apply_attention_variant = _MODULE.apply_attention_variant
