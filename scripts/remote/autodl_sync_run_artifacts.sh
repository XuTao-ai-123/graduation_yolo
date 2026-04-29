#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "$SCRIPT_DIR/autodl_common.sh"

RUN_DIR=""
PERSIST_DIR=""
ALLOW_MISSING_RUN_DIR=0
QUIET=0
EXTRA_FILES=()

usage() {
  echo "usage: bash scripts/remote/autodl_sync_run_artifacts.sh --run-dir <runtime_run_dir> [--persist-dir <persist_run_dir>] [--extra-file <file>] [--allow-missing-run-dir] [--quiet]" >&2
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --run-dir)
      RUN_DIR="$2"
      shift 2
      ;;
    --persist-dir)
      PERSIST_DIR="$2"
      shift 2
      ;;
    --extra-file)
      EXTRA_FILES+=("$2")
      shift 2
      ;;
    --allow-missing-run-dir)
      ALLOW_MISSING_RUN_DIR=1
      shift
      ;;
    --quiet)
      QUIET=1
      shift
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

if [[ -z "$PERSIST_DIR" ]]; then
  PERSIST_DIR="$(persist_run_dir_from_runtime_dir "$RUN_DIR")"
fi

run_file_count=0
extra_file_count=0

sync_run_file() {
  local src="$1"
  local rel_path="${src#$RUN_DIR/}"
  copy_file_if_present "$src" "$PERSIST_DIR/$rel_path"
  run_file_count=$((run_file_count + 1))
}

sync_extra_file() {
  local src="$1"
  local dest
  dest="$(persist_path_for_runtime_path "$src")"
  copy_file_if_present "$src" "$dest"
  extra_file_count=$((extra_file_count + 1))
}

if [[ -d "$RUN_DIR" ]]; then
  while IFS= read -r -d '' src; do
    sync_run_file "$src"
  done < <(
    find "$RUN_DIR" -maxdepth 1 -type f \
      \( -name '*.csv' -o -name '*.yaml' -o -name '*.png' -o -name '*.jpg' -o -name '*.jpeg' -o -name '*.txt' \) \
      -print0 2>/dev/null
  )

  while IFS= read -r -d '' src; do
    sync_run_file "$src"
  done < <(
    find "$RUN_DIR/weights" -maxdepth 1 -type f -print0 2>/dev/null
  )
elif [[ "$ALLOW_MISSING_RUN_DIR" -ne 1 ]]; then
  echo "[backup] run dir not found: $RUN_DIR" >&2
  exit 1
fi

for extra_file in "${EXTRA_FILES[@]}"; do
  if [[ -f "$extra_file" ]]; then
    sync_extra_file "$extra_file"
  fi
done

if [[ "$QUIET" -ne 1 ]]; then
  echo "[backup] run_dir=$RUN_DIR"
  echo "[backup] persist_dir=$PERSIST_DIR"
  echo "[backup] synced_run_files=$run_file_count"
  echo "[backup] synced_extra_files=$extra_file_count"
fi
