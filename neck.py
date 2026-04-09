import os
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path


os.environ.setdefault("PYTHONUTF8", "1")
if os.name == "nt":
    os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")

_SRC_NECK = Path(__file__).resolve().parent / "src" / "neck.py"
_SPEC = spec_from_file_location("codex_neck_impl", _SRC_NECK)
if _SPEC is None or _SPEC.loader is None:
    raise ImportError(f"Failed to load neck module from {_SRC_NECK}")

_MODULE = module_from_spec(_SPEC)
_SPEC.loader.exec_module(_MODULE)

NECK_FUSION_PRESETS = _MODULE.NECK_FUSION_PRESETS
NECK_FUSION_CHOICES = _MODULE.NECK_FUSION_CHOICES
WeightedResizeFusion = _MODULE.WeightedResizeFusion
BiFPNDetectAdapter = _MODULE.BiFPNDetectAdapter
DetectFusionWrapper = _MODULE.DetectFusionWrapper
apply_neck_variant = _MODULE.apply_neck_variant
