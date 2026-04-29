import argparse
import os
from pathlib import Path

from runtime import configure_runtime

configure_runtime()

from attention import ATTENTION_CHOICES, parse_attention_layers
from attention_trainer import AttentionDetectionTrainer
from dataset_cache import ensure_dataset_cache
from experiment_meta import save_experiment_meta
from losses import CLS_LOSS_CHOICES
from neck import NECK_FUSION_CHOICES
from ultralytics import YOLO


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Train YOLOv8 for water surface target detection (baseline + reproducible training).")
    p.add_argument("--model", type=str, default="yolov8n.pt", help="YOLO model to start from (e.g. yolov8n.pt, yolov8s.pt).")
    p.add_argument("--data", type=str, required=True, help="Path to dataset.yaml.")
    p.add_argument("--epochs", type=int, default=300)
    p.add_argument("--imgsz", type=int, default=640)
    p.add_argument("--batch", type=int, default=16)
    p.add_argument("--optimizer", type=str, default="SGD", help="Optimizer name used by ultralytics (SGD is recommended by your report).")
    p.add_argument("--lr0", type=float, default=0.01)
    p.add_argument("--momentum", type=float, default=0.937)
    p.add_argument("--weight_decay", type=float, default=0.0005)
    p.add_argument("--device", type=str, default="0", help="''0'' for GPU 0; 'cpu' for CPU.")
    p.add_argument("--workers", type=int, default=8)
    p.add_argument("--project", type=str, default="models/experiments")
    p.add_argument("--name", type=str, default="yolov8n_base")
    p.add_argument("--resume", type=str, default="", help="Optional checkpoint path to resume training.")
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--fraction", type=float, default=1.0, help="Fraction of the training set to use. Helpful for smoke tests.")
    p.add_argument("--patience", type=int, default=100, help="Early stopping patience in epochs.")
    p.add_argument("--close_mosaic", type=int, default=10, help="Disable mosaic augmentation in the last N epochs.")
    p.add_argument("--attention", type=str, default="none", choices=ATTENTION_CHOICES, help="Attention ablation preset.")
    p.add_argument("--attention_layers", type=str, default="", help="Optional comma-separated layer indices to override the attention preset.")
    p.add_argument("--neck_fusion", type=str, default="none", choices=NECK_FUSION_CHOICES, help="Neck/head fusion ablation preset.")
    p.add_argument("--cls_loss", type=str, default="bce", choices=CLS_LOSS_CHOICES, help="Classification loss variant.")
    p.add_argument("--vfl_gamma", type=float, default=2.0, help="Varifocal Loss gamma. Only used when --cls_loss varifocal.")
    p.add_argument("--vfl_alpha", type=float, default=0.75, help="Varifocal Loss alpha. Only used when --cls_loss varifocal.")
    p.add_argument("--notes", type=str, default="", help="Optional free-text note saved with experiment metadata.")
    p.add_argument("--cache", action="store_true", help="Cache images for faster training.")
    p.add_argument("--exist_ok", action="store_true", help="Allow overwriting existing run directory.")
    p.add_argument("--wandb", action="store_true", help="Enable Weights & Biases logging (requires wandb auth).")
    return p.parse_args()


def main() -> None:
    args = parse_args()

    # Make runs reproducible as much as ultralytics allows.
    if args.seed is not None:
        os.environ["PYTHONHASHSEED"] = str(args.seed)

    if args.wandb:
        # Let ultralytics pick up wandb configuration; this just ensures WANDB is in "online" mode.
        os.environ.setdefault("WANDB_MODE", "online")

    ensure_dataset_cache(args.data, train_fraction=args.fraction)

    model = YOLO(args.model)
    attention_layers = parse_attention_layers(args.attention, args.attention_layers)
    AttentionDetectionTrainer.attention_variant = args.attention
    AttentionDetectionTrainer.attention_layers_spec = args.attention_layers
    AttentionDetectionTrainer.neck_variant = args.neck_fusion
    AttentionDetectionTrainer.cls_loss_variant = args.cls_loss
    AttentionDetectionTrainer.vfl_gamma = args.vfl_gamma
    AttentionDetectionTrainer.vfl_alpha = args.vfl_alpha

    train_kwargs = dict(
        data=args.data,
        epochs=args.epochs,
        imgsz=args.imgsz,
        batch=args.batch,
        optimizer=args.optimizer,
        lr0=args.lr0,
        momentum=args.momentum,
        weight_decay=args.weight_decay,
        device=args.device,
        workers=args.workers,
        project=args.project,
        name=args.name,
        seed=args.seed,
        fraction=args.fraction,
        patience=args.patience,
        close_mosaic=args.close_mosaic,
    )

    if args.resume:
        train_kwargs["resume"] = args.resume

    if args.cache:
        train_kwargs["cache"] = True

    # Avoid accidental overwrites.
    train_kwargs["exist_ok"] = bool(args.exist_ok)

    model.train(trainer=AttentionDetectionTrainer, **train_kwargs)

    save_dir = Path(model.trainer.save_dir)
    meta = {
        "model_init": args.model,
        "data": str(Path(args.data).resolve()),
        "attention": args.attention,
        "attention_layers": attention_layers,
        "neck_fusion": args.neck_fusion,
        "cls_loss": args.cls_loss,
        "vfl_gamma": args.vfl_gamma,
        "vfl_alpha": args.vfl_alpha,
        "epochs": args.epochs,
        "imgsz": args.imgsz,
        "batch": args.batch,
        "optimizer": args.optimizer,
        "lr0": args.lr0,
        "momentum": args.momentum,
        "weight_decay": args.weight_decay,
        "device": args.device,
        "fraction": args.fraction,
        "notes": args.notes,
    }
    meta_path = save_experiment_meta(save_dir, meta)
    print(f"[meta] Saved experiment metadata to {meta_path}")


if __name__ == "__main__":
    main()
