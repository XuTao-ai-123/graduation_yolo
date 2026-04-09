# Single Source Of Truth

This file defines the only supported layout for local work and AutoDL runs.
If a path problem appears, follow this document first instead of patching
individual scripts.

## Standard Layout

Local code:

```text
d:\Z\graduation_yolo
```

Local dataset:

```text
d:\Z\data\yolo_format
```

AutoDL code:

```text
/root/autodl-tmp/graduation_yolo
```

AutoDL standard dataset root:

```text
/root/autodl-tmp/data/yolo_format
```

AutoDL persistent file storage:

```text
/root/autodl-fs
```

## Sync Rules

- Code is synced by Git only.
- Dataset files do not go into Git.
- Training outputs are written to `runs/` first.
- Important outputs are copied to `autodl-fs` for long-term storage.

Local update flow:

```bash
cd d:\Z\graduation_yolo
git add .
git commit -m "update project"
git push
```

AutoDL update flow:

```bash
cd /root/autodl-tmp/graduation_yolo
git pull
```

## AutoDL Preflight

Always run this before training:

```bash
cd /root/autodl-tmp/graduation_yolo
bash scripts/autodl_doctor.sh
```

If the standard dataset root is missing but a complete dataset still exists in
file storage or an old recovery directory, restore it with:

```bash
cd /root/autodl-tmp/graduation_yolo
bash scripts/autodl_restore_data.sh
```

## Unified Training Entry

Use one command family only:

```bash
cd /root/autodl-tmp/graduation_yolo
bash scripts/autodl_train.sh stage1
bash scripts/autodl_train.sh stage2_ca
bash scripts/autodl_train.sh stage2_cbam
bash scripts/autodl_train.sh stage3_varifocal
bash scripts/autodl_train.sh official
```

## Official Experiment Order

1. `yolov8n_base`
2. `yolov8n_eca_neck`
3. `yolov8n_ca_neck`
4. `yolov8n_cbam_neck`
5. `yolov8n_varifocal`
6. `yolov8n_bifpn_detect`

## Recovery-Only Path

This path is not a standard training root anymore. Use it only as a possible
recovery source:

```text
/root/autodl-tmp/yolo_format
```

If training fails because of dataset paths, do not edit stage scripts first.
Run this first:

```bash
bash scripts/autodl_doctor.sh
```
