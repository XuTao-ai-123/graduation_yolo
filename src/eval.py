import argparse

from runtime import configure_runtime

configure_runtime()

from attention import ATTENTION_CHOICES, apply_attention_variant
from dataset_cache import ensure_dataset_cache
from neck import NECK_FUSION_CHOICES, apply_neck_variant
from ultralytics import YOLO


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Validate YOLO model and print mAP/precision/recall.")
    p.add_argument("--weights", type=str, required=True, help="Path to weights, e.g. models/core/name/weights/best.pt")
    p.add_argument("--data", type=str, required=True, help="Path to dataset.yaml.")
    p.add_argument("--imgsz", type=int, default=640)
    p.add_argument("--batch", type=int, default=16)
    p.add_argument("--device", type=str, default="0", help="''0'' for GPU 0; 'cpu' for CPU.")
    p.add_argument("--split", type=str, default="test", help="Dataset split to evaluate: train/val/test (depends on dataset yaml).")
    p.add_argument("--attention", type=str, default="none", choices=ATTENTION_CHOICES, help="Optionally inject attention into a plain base model/checkpoint.")
    p.add_argument("--attention_layers", type=str, default="", help="Optional comma-separated layer indices to override the attention preset.")
    p.add_argument("--neck_fusion", type=str, default="none", choices=NECK_FUSION_CHOICES, help="Optionally inject a neck/head fusion variant into a plain base model/checkpoint.")
    return p.parse_args()


def main() -> None:
    args = parse_args()

    ensure_dataset_cache(args.data)

    model = YOLO(args.weights)
    apply_attention_variant(model, variant=args.attention, layers_spec=args.attention_layers)
    apply_neck_variant(model, variant=args.neck_fusion)

    # ultralytics will compute metrics and save a results file under the run directory.
    model.val(
        data=args.data,
        imgsz=args.imgsz,
        batch=args.batch,
        device=args.device,
        split=args.split,
    )


if __name__ == "__main__":
    main()
