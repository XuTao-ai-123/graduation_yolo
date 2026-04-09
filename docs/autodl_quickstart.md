# AutoDL Quickstart

## Step 1

Upload these two folders to the same workspace:

```text
/root/autodl-tmp/graduation_yolo
/root/autodl-tmp/data/yolo_format
```

After upload, this path must exist:

```text
/root/autodl-tmp/data/yolo_format/dataset.yaml
```

## Step 2

Open a terminal in AutoDL and run:

```bash
cd /root/autodl-tmp
nvidia-smi
python -V
pip install -r graduation_yolo/requirements.txt
```

## Step 3

Run a fast environment check:

```bash
cd /root/autodl-tmp/graduation_yolo
python scripts/analyze_dataset.py --data /root/autodl-tmp/data/yolo_format/dataset.yaml
```

If this runs successfully, the code path and dataset path are both correct.

## Step 4

Run stage 1 official experiments first:

```bash
cd /root/autodl-tmp/graduation_yolo
bash scripts/autodl_run_stage1.sh
```

This script trains:

1. `yolov8n_base`
2. `yolov8n_eca_neck`

## Step 5

After both runs finish, keep these files from each run:

```text
outputs/<run_name>/weights/best.pt
outputs/<run_name>/results.csv
outputs/<run_name>/args.yaml
outputs/<run_name>/experiment_meta.yaml
outputs/<run_name>/results.png
```

## Step 6

Come back to local after stage 1 is done.

Then we will do:

1. summary table
2. baseline vs ECA comparison
3. robustness grouped evaluation
4. paper result analysis

## If you want to continue on AutoDL

Run the full four-experiment script:

```bash
cd /root/autodl-tmp/graduation_yolo
bash scripts/autodl_run_official.sh
```
