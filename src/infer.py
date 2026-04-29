import argparse
from pathlib import Path

from runtime import configure_runtime

configure_runtime()

from attention import ATTENTION_CHOICES, apply_attention_variant
from neck import NECK_FUSION_CHOICES, apply_neck_variant
from ultralytics import YOLO


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Run inference for local debugging.")
    p.add_argument("--weights", type=str, required=True, help="Path to .pt weights.")
    p.add_argument("--source", type=str, required=True, help="Image/video path, or a folder path.")
    p.add_argument("--imgsz", type=int, default=640)
    p.add_argument("--conf", type=float, default=0.25)
    p.add_argument("--iou", type=float, default=0.7)
    p.add_argument("--device", type=str, default="0")
    p.add_argument("--attention", type=str, default="none", choices=ATTENTION_CHOICES, help="Optionally inject attention into a plain base model/checkpoint.")
    p.add_argument("--attention_layers", type=str, default="", help="Optional comma-separated layer indices to override the attention preset.")
    p.add_argument("--neck_fusion", type=str, default="none", choices=NECK_FUSION_CHOICES, help="Optionally inject a neck/head fusion variant into a plain base model/checkpoint.")
    p.add_argument("--save", action="store_true", help="Save annotated images.")
    p.add_argument("--project", type=str, default="results/inference")
    p.add_argument("--name", type=str, default="infer_debug")
    return p.parse_args()


def main() -> None:
    args = parse_args()

    model = YOLO(args.weights)
    apply_attention_variant(model, variant=args.attention, layers_spec=args.attention_layers)
    apply_neck_variant(model, variant=args.neck_fusion)

    source = str(Path(args.source))
    results = model.predict(
        source=source,
        imgsz=args.imgsz,
        conf=args.conf,
        iou=args.iou,
        device=args.device,
        save=args.save,
        project=args.project,
        name=args.name,
    )

    # Print a short summary for convenience.
    num_imgs = len(results)
    print(f"[infer] Done. results for {num_imgs} input(s).")


if __name__ == "__main__":
    main()
