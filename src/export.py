import argparse
import os

from runtime import configure_runtime

configure_runtime()

from attention import ATTENTION_CHOICES, apply_attention_variant
from neck import NECK_FUSION_CHOICES, apply_neck_variant
from ultralytics import YOLO


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Export trained YOLO weights to deployment formats.")
    p.add_argument("--weights", type=str, required=True, help="Path to best.pt (or any .pt).")
    p.add_argument("--imgsz", type=int, default=640)
    p.add_argument("--device", type=str, default="0", help="GPU id or 'cpu'.")
    p.add_argument(
        "--format",
        type=str,
        default="onnx",
        choices=["onnx", "torchscript", "openvino", "tflite", "edgetpu", "coreml", "engine"],
        help="Export format. 'engine' requires TensorRT environment.",
    )
    p.add_argument("--attention", type=str, default="none", choices=ATTENTION_CHOICES, help="Optionally inject attention into a plain base model/checkpoint.")
    p.add_argument("--attention_layers", type=str, default="", help="Optional comma-separated layer indices to override the attention preset.")
    p.add_argument("--neck_fusion", type=str, default="none", choices=NECK_FUSION_CHOICES, help="Optionally inject a neck/head fusion variant into a plain base model/checkpoint.")
    p.add_argument("--half", action="store_true", help="Use FP16 when supported by exporter.")
    return p.parse_args()


def main() -> None:
    args = parse_args()

    if args.format in {"onnx", "engine"}:
        # Keep training/eval behavior unchanged, only switch to ONNX-safe resize
        # path while exporting models that include custom neck fusion blocks.
        os.environ.setdefault("YOLO_EXPORT_ONNX_SAFE", "1")

    model = YOLO(args.weights)
    apply_attention_variant(model, variant=args.attention, layers_spec=args.attention_layers)
    apply_neck_variant(model, variant=args.neck_fusion)

    export_kwargs = dict(
        imgsz=args.imgsz,
        device=args.device,
        format=args.format,
    )
    if args.half:
        export_kwargs["half"] = True

    model.export(**export_kwargs)


if __name__ == "__main__":
    main()
