#!/usr/bin/env bash
set -euo pipefail

STAGE="${1:-stage1}"
PROJECT_ROOT="${PROJECT_ROOT:-/root/autodl-tmp/graduation_yolo}"

cd "$PROJECT_ROOT"
mkdir -p results/logs

timestamp="$(date +%Y%m%d_%H%M%S)"
log_path="results/logs/${STAGE}_v5_${timestamp}.log"
pid_path="results/logs/${STAGE}_v5.pid"

nohup bash "scripts/train/autodl_train.sh" "$STAGE" > "$log_path" 2>&1 < /dev/null &
pid="$!"
echo "$pid" > "$pid_path"

echo "[launch] stage=$STAGE"
echo "[launch] pid=$pid"
echo "[launch] log=$log_path"
