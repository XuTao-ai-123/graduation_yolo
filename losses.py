import os
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path


os.environ.setdefault("PYTHONUTF8", "1")
if os.name == "nt":
    os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")

_SRC_LOSSES = Path(__file__).resolve().parent / "src" / "losses.py"
_SPEC = spec_from_file_location("codex_losses_impl", _SRC_LOSSES)
if _SPEC is None or _SPEC.loader is None:
    raise ImportError(f"Failed to load losses module from {_SRC_LOSSES}")

_MODULE = module_from_spec(_SPEC)
_SPEC.loader.exec_module(_MODULE)

CLS_LOSS_CHOICES = _MODULE.CLS_LOSS_CHOICES
ProposalDetectionLoss = _MODULE.ProposalDetectionLoss
build_detection_criterion = _MODULE.build_detection_criterion
