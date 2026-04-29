#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "$SCRIPT_DIR/autodl_common.sh"

RUN_DIR=""
INTERVAL="${BACKUP_INTERVAL:-180}"
EXTRA_FILES=()

usage() {
  echo "usage: bash scripts/remote/autodl_watch_run_backup.sh --run-dir <runtime_run_dir> [--interval <seconds>] [--extra-file <file>]" >&2
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --run-dir)
      RUN_DIR="$2"
      shift 2
      ;;
    --interval)
      INTERVAL="$2"
      shift 2
      ;;
    --extra-file)
      EXTRA_FILES+=("$2")
      shift 2
      ;;
    *)
      usage
      exit 1
      ;;
  esac
done

if [[ -z "$RUN_DIR" ]]; then
  usage
  exit 1
fi

PROJECT_ROOT="$(resolve_project_root)"
RUN_NAME="$(basename "$RUN_DIR")"
PID_PATH="$PROJECT_ROOT/results/logs/${RUN_NAME}_backup_watch.pid"
mkdir -p "$PROJECT_ROOT/results/logs"

if [[ -f "$PID_PATH" ]]; then
  existing_pid="$(cat "$PID_PATH" 2>/dev/null || true)"
  if [[ -n "$existing_pid" ]] && kill -0 "$existing_pid" 2>/dev/null; then
    echo "[watch] already running for $RUN_NAME (pid=$existing_pid)"
    exit 0
  fi
fi

echo "$$" > "$PID_PATH"

cleanup() {
  bash "$SCRIPT_DIR/autodl_sync_run_artifacts.sh" \
    --run-dir "$RUN_DIR" \
    --allow-missing-run-dir \
    --quiet \
    "${extra_args[@]}" || true

  if [[ -f "$PID_PATH" ]] && [[ "$(cat "$PID_PATH" 2>/dev/null || true)" == "$$" ]]; then
    rm -f "$PID_PATH"
  fi
}

extra_args=()
for extra_file in "${EXTRA_FILES[@]}"; do
  extra_args+=(--extra-file "$extra_file")
done

trap cleanup EXIT INT TERM

echo "[watch] run=$RUN_NAME"
echo "[watch] run_dir=$RUN_DIR"
echo "[watch] interval=${INTERVAL}s"

while true; do
  bash "$SCRIPT_DIR/autodl_sync_run_artifacts.sh" \
    --run-dir "$RUN_DIR" \
    --allow-missing-run-dir \
    --quiet \
    "${extra_args[@]}" || true
  sleep "$INTERVAL"
done
