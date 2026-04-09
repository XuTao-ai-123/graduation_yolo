from pathlib import Path

import yaml


def save_experiment_meta(save_dir: str | Path, payload: dict) -> Path:
    save_path = Path(save_dir) / "experiment_meta.yaml"
    save_path.write_text(yaml.safe_dump(payload, sort_keys=False, allow_unicode=True), encoding="utf-8")
    return save_path
