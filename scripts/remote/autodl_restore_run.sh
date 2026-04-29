#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "$SCRIPT_DIR/autodl_common.sh"

RUN_NAME=""
PROJECT_REL=""
RUN_DIR=""
PERSIST_DIR=""

usage() {
  echo "usage: bash scripts/remote/autodl_restore_run.sh [--run-name <name>] [--project <project_rel>] [--run-dir <runtime_run_dir>] [--persist-dir <persist_run_dir>]" >&2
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
    --persist-dir)
      PERSIST_DIR="$2"
      shift 2
      ;;
    *)
      usage
      exit 1
      ;;
  esac
done

PROJECT_ROOT="$(resolve_project_root)"
PERSIST_ROOT="$(resolve_persist_root)"

if [[ -z "$RUN_DIR" && -n "$PROJECT_REL" && -n "$RUN_NAME" ]]; then
  RUN_DIR="$(runtime_run_dir_from_project_name "$PROJECT_REL" "$RUN_NAME")"
fi

if [[ -z "$PERSIST_DIR" && -n "$RUN_DIR" ]]; then
  PERSIST_DIR="$(persist_run_dir_from_runtime_dir "$RUN_DIR")"
fi

if [[ -n "$PERSIST_DIR" && ! -d "$PERSIST_DIR" ]]; then
  PERSIST_DIR=""
fi

if [[ -z "$PERSIST_DIR" && -n "$RUN_NAME" ]]; then
  PERSIST_DIR="$(find_persisted_run_dir_by_name "$RUN_NAME")"
fi

if [[ -z "$PERSIST_DIR" || ! -d "$PERSIST_DIR" ]]; then
  echo "[restore] persisted run not found." >&2
  exit 1
fi

if [[ -z "$RUN_DIR" ]]; then
  relative_path="${PERSIST_DIR#$PERSIST_ROOT/}"
  RUN_DIR="$PROJECT_ROOT/$relative_path"
fi

copy_tree_contents "$PERSIST_DIR" "$RUN_DIR"

echo "[restore] source=$PERSIST_DIR"
echo "[restore] target=$RUN_DIR"

if [[ -f "$RUN_DIR/weights/last.pt" ]]; then
  echo "[restore] checkpoint=$RUN_DIR/weights/last.pt"
elif [[ -f "$RUN_DIR/weights/best.pt" ]]; then
  echo "[restore] checkpoint=$RUN_DIR/weights/best.pt"
fi
