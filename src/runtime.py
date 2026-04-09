import os


def configure_runtime() -> None:
    """Apply lightweight runtime fixes for local Windows development."""
    os.environ.setdefault("PYTHONUTF8", "1")

    # Some Windows Python environments load duplicate OpenMP runtimes when
    # importing torch/ultralytics. Defaulting this env var keeps local scripts
    # usable without affecting Linux/AutoDL runs.
    if os.name == "nt":
        os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
