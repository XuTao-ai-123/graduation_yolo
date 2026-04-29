#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "$SCRIPT_DIR/autodl_common.sh"

RUN_NAME=""
PROJECT_REL=""
RUN_DIR=""
RESUME_PATH=""
BACKUP_INTERVAL="${BACKUP_INTERVAL:-180}"
LOG_FILES=()

usage() {
  echo "usage: bash scripts/remote/autodl_train_guard.sh [--run-name <name>] [--project <project_rel>] [--run-dir <runtime_run_dir>] [--resume <checkpoint>] [--log-file <file>] [--backup-interval <seconds>] -- <command...>" >&2
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --run-name)
      RUN_NAME="$2"
      shift 2
      ;;
    --project)
      PROJECT_REL="$2"
      shift 2
      ;;
    --run-dir)
      RUN_DIR="$2"
      shift 2
      ;;
    --resume)
      RESUME_PATH="$2"
      shift 2
      ;;
    --log-file)
      LOG_FILES+=("$2")
      shift 2
      ;;
    --backup-interval)
      BACKUP_INTERVAL="$2"
      shift 2
      ;;
    --)
      shift
      break
      ;;
    *)
      usage
      exit 1
      ;;
  esac
done

if [[ $# -eq 0 ]]; then
  usage
  exit 1
fi

if [[ -z "$RUN_DIR" && -n "$RESUME_PATH" ]]; then
  RUN_DIR="$(dirname "$(dirname "$RESUME_PATH")")"
fi

if [[ -z "$RUN_DIR" && -n "$PROJECT_REL" && -n "$RUN_NAME" ]]; then
  RUN_DIR="$(runtime_run_dir_from_project_name "$PROJECT_REL" "$RUN_NAME")"
fi

if [[ -z "$RUN_NAME" && -n "$RUN_DIR" ]]; then
  RUN_NAME="$(basename "$RUN_DIR")"
fi

if [[ -z "$RUN_DIR" ]]; then
  echo "[guard] could not resolve runtime run directory." >&2
  exit 1
fi

if [[ -n "$RESUME_PATH" && ! -f "$RESUME_PATH" ]]; then
  echo "[guard] checkpoint missing, trying persisted restore..."
  restore_args=()
  if [[ -n "$RUN_NAME" ]]; then
    restore_args+=(--run-name "$RUN_NAME")
  fi
  if [[ -n "$PROJECT_REL" ]]; then
    restore_args+=(--project "$PROJECT_REL")
  fi
  restore_args+=(--run-dir "$RUN_DIR")
  bash "$SCRIPT_DIR/autodl_restore_run.sh" "${restore_args[@]}"
fi

watch_args=(--run-dir "$RUN_DIR" --interval "$BACKUP_INTERVAL")
for log_file in "${LOG_FILES[@]}"; do
  watch_args+=(--extra-file "$log_file")
done

bash "$SCRIPT_DIR/autodl_watch_run_backup.sh" "${watch_args[@]}" &
WATCH_PID="$!"

echo "[guard] run=${RUN_NAME:-$(basename "$RUN_DIR")}"
echo "[guard] run_dir=$RUN_DIR"
echo "[guard] backup_interval=${BACKUP_INTERVAL}s"

set +e
"$@"
status=$?
set -e

kill "$WATCH_PID" 2>/dev/null || true
wait "$WATCH_PID" 2>/dev/null || true

sync_args=(--run-dir "$RUN_DIR" --allow-missing-run-dir)
for log_file in "${LOG_FILES[@]}"; do
  sync_args+=(--extra-file "$log_file")
done
bash "$SCRIPT_DIR/autodl_sync_run_artifacts.sh" "${sync_args[@]}" || true

exit "$status"
