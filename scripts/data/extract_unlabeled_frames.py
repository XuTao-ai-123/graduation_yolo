import argparse
import csv
from pathlib import Path

import cv2


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Extract unlabeled frames from SMD videos for semi-supervised training.")
    parser.add_argument("--videos-root", type=str, required=True, help="Root directory containing .avi videos.")
    parser.add_argument("--output-images", type=str, required=True, help="Directory to save extracted frames.")
    parser.add_argument("--frame-step", type=int, default=30, help="Take one frame every N frames.")
    parser.add_argument("--max-frames-per-video", type=int, default=300, help="Upper limit per video.")
    parser.add_argument("--prefix", type=str, default="smd", help="Filename prefix for extracted frames.")
    parser.add_argument("--manifest", type=str, default="", help="Optional CSV output path.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    videos_root = Path(args.videos_root).resolve()
    output_dir = Path(args.output_images).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = Path(args.manifest).resolve() if args.manifest else output_dir.parent / "frame_manifest.csv"

    videos = sorted(videos_root.rglob("*.avi"))
    if not videos:
        raise SystemExit(f"No .avi videos found under {videos_root}")

    rows = []
    total_saved = 0
    for video_path in videos:
        cap = cv2.VideoCapture(str(video_path))
        if not cap.isOpened():
            print(f"[warn] failed to open {video_path}")
            continue

        frame_idx = 0
        saved_for_video = 0
        stem = video_path.stem.replace(" ", "_")
        while True:
            ok, frame = cap.read()
            if not ok:
                break

            if frame_idx % args.frame_step == 0:
                out_name = f"{args.prefix}_{stem}_{frame_idx:06d}.jpg"
                out_path = output_dir / out_name
                cv2.imwrite(str(out_path), frame)
                rows.append(
                    {
                        "video": str(video_path),
                        "frame_index": frame_idx,
                        "image_path": str(out_path),
                    }
                )
                saved_for_video += 1
                total_saved += 1
                if saved_for_video >= args.max_frames_per_video:
                    break
            frame_idx += 1

        cap.release()
        print(f"[extract] {video_path.name}: saved={saved_for_video}")

    with manifest_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["video", "frame_index", "image_path"])
        writer.writeheader()
        writer.writerows(rows)

    print(f"Saved {total_saved} frames to {output_dir}")
    print(f"Manifest: {manifest_path}")


if __name__ == "__main__":
    main()
