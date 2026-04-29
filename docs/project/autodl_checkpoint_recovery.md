# AutoDL Checkpoint Recovery

## Purpose

These scripts reduce the risk of losing long-running training jobs when an AutoDL instance is stopped by accident.

## Persistent Backup Location

- Runtime project root: `/root/autodl-tmp/graduation_yolo`
- Persistent backup root: `/root/autodl-fs/graduation_yolo_persist`

Run artifacts are mirrored from the runtime `runs/detect/...` tree into the persistent root.

## What Gets Backed Up

For each run, the backup watcher syncs:

- `weights/last.pt`
- `weights/best.pt`
- top-level `*.csv`
- top-level `*.yaml`
- top-level `*.png`
- top-level `*.jpg`
- top-level `*.txt`

The default sync interval is `180` seconds.

## Future Training

Stage scripts now launch training through:

```bash
bash scripts/remote/autodl_train_guard.sh ...
```

That wrapper starts a background watcher automatically and does a final sync when training exits.

## Restore a Run

Restore a persisted run back into the runtime workspace:

```bash
cd /root/autodl-tmp/graduation_yolo
bash scripts/remote/autodl_restore_run.sh --run-name yolov8n_base3
```

## Resume a Run

The resume helper now tries local checkpoint first, then restores from persistent storage if needed:

```bash
cd /root/autodl-tmp/graduation_yolo
bash scripts/remote/autodl_resume_run_bg.sh yolov8n_base3
```

## Protect a Run That Is Already Training

If a run is already active and was started before the guard script existed, attach a watcher without restarting training:

```bash
cd /root/autodl-tmp/graduation_yolo
nohup bash scripts/remote/autodl_watch_run_backup.sh \
  --run-dir /root/autodl-tmp/graduation_yolo/runs/detect/models/core/yolov8n_base3 \
  > results/logs/yolov8n_base3_backup_watch.log 2>&1 < /dev/null &
```
