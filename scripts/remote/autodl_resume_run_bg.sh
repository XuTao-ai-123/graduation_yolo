#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "$SCRIPT_DIR/autodl_common.sh"

RUN_NAME="${1:-yolov8n_base3}"
CHECKPOINT_PATH="${2:-}"

PROJECT_ROOT="$(resolve_project_root)"
DATA_YAML="$(resolve_data_yaml)"
PYTHON_BIN="$(resolve_python_bin)"
RUN_DIR=""

if [[ -z "$CHECKPOINT_PATH" ]]; then
  RUN_DIR="$(runtime_run_dir_from_project_name "models/core" "$RUN_NAME")"
  CHECKPOINT_PATH="$RUN_DIR/weights/last.pt"
fi

if [[ ! -f "$CHECKPOINT_PATH" ]]; then
  existing_run_dir="$(find_runtime_run_dir_by_name "$RUN_NAME")"
  if [[ -n "$existing_run_dir" && -f "$existing_run_dir/weights/last.pt" ]]; then
    RUN_DIR="$existing_run_dir"
    CHECKPOINT_PATH="$RUN_DIR/weights/last.pt"
  fi
fi

if [[ ! -f "$CHECKPOINT_PATH" ]]; then
  echo "[resume] local checkpoint missing, restoring from persistent storage..."
  restore_args=(--run-name "$RUN_NAME")
  if [[ -n "$RUN_DIR" ]]; then
    restore_args+=(--run-dir "$RUN_DIR")
  fi
  bash "$SCRIPT_DIR/autodl_restore_run.sh" "${restore_args[@]}"
fi

if [[ -z "$RUN_DIR" ]]; then
  candidate_run_dir="$(dirname "$(dirname "$CHECKPOINT_PATH")")"
  if [[ -d "$candidate_run_dir" ]]; then
    RUN_DIR="$candidate_run_dir"
  else
    RUN_DIR="$(find_runtime_run_dir_by_name "$RUN_NAME")"
  fi
fi

CHECKPOINT_PATH="$RUN_DIR/weights/last.pt"

if [[ ! -f "$CHECKPOINT_PATH" ]]; then
  echo "[resume] checkpoint not found after restore: $CHECKPOINT_PATH" >&2
  exit 1
fi

cd "$PROJECT_ROOT"
mkdir -p results/logs

timestamp="$(date +%Y%m%d_%H%M%S)"
log_path="results/logs/${RUN_NAME}_resume_${timestamp}.log"
pid_path="results/logs/${RUN_NAME}_resume.pid"

nohup bash "$PROJECT_ROOT/scripts/remote/autodl_train_guard.sh" \
  --run-name "$RUN_NAME" \
  --run-dir "$RUN_DIR" \
  --resume "$CHECKPOINT_PATH" \
  --log-file "$PROJECT_ROOT/$log_path" \
  -- "$PYTHON_BIN" src/train.py \
  --data "$DATA_YAML" \
  --resume "$CHECKPOINT_PATH" \
  --device 0 > "$log_path" 2>&1 < /dev/null &

pid="$!"
echo "$pid" > "$pid_path"

echo "[resume] run=$RUN_NAME"
echo "[resume] run_dir=$RUN_DIR"
echo "[resume] checkpoint=$CHECKPOINT_PATH"
echo "[resume] pid=$pid"
echo "[resume] log=$log_path"
