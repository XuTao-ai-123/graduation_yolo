#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "$SCRIPT_DIR/autodl_common.sh"

RUN_NAME="${RUN_NAME:-yolov8n_cbam_neck_bifpn}"
PROJECT_REL="${PROJECT_REL:-models/core}"
INTERVAL="${INTERVAL:-60}"
RUN_ONCE=0

usage() {
  cat <<EOF
usage: bash scripts/remote/autodl_watch_progress.sh [--run-name <name>] [--project <project_rel>] [--interval <seconds>] [--once]

Examples:
  bash scripts/remote/autodl_watch_progress.sh --run-name yolov8n_cbam_neck_bifpn
  bash scripts/remote/autodl_watch_progress.sh --run-name yolov8n_cbam_neck_bifpn --interval 30
  bash scripts/remote/autodl_watch_progress.sh --run-name yolov8n_cbam_neck_bifpn --once
EOF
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
    --interval)
      INTERVAL="$2"
      shift 2
      ;;
    --once)
      RUN_ONCE=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      usage
      exit 1
      ;;
  esac
done

PROJECT_ROOT="$(resolve_project_root)"
PYTHON_BIN="$(resolve_python_bin)"

cd "$PROJECT_ROOT"

resolve_run_dir() {
  local project_rel="$1"
  local run_name="$2"
  local candidate=""

  if candidate="$(runtime_run_dir_from_project_name "$project_rel" "$run_name" 2>/dev/null)" && [[ -d "$candidate" ]]; then
    echo "$candidate"
    return 0
  fi

  candidate="$(find_runtime_run_dir_by_name "$run_name" || true)"
  if [[ -n "$candidate" && -d "$candidate" ]]; then
    echo "$candidate"
  fi
}

resolve_total_epochs() {
  local run_dir="$1"
  local value=""

  if [[ -f "$run_dir/experiment_meta.yaml" ]]; then
    value="$(grep -E '^epochs:' "$run_dir/experiment_meta.yaml" | head -n 1 | awk '{print $2}' | tr -d '"' || true)"
  fi

  if [[ -z "$value" && -f "$run_dir/args.yaml" ]]; then
    value="$(grep -E '^epochs:' "$run_dir/args.yaml" | head -n 1 | awk '{print $2}' | tr -d '"' || true)"
  fi

  if [[ -z "$value" ]]; then
    value="300"
  fi

  echo "$value"
}

run_is_active() {
  local run_name="$1"
  pgrep -af "src/train.py" 2>/dev/null | grep -F -- "--name $run_name" >/dev/null 2>&1
}

snapshot_metrics() {
  local results_csv="$1"
  local total_epochs="$2"

  "$PYTHON_BIN" - "$results_csv" "$total_epochs" <<'PY'
import csv
import sys
from pathlib import Path

path = Path(sys.argv[1])
total_epochs = sys.argv[2]

with path.open("r", encoding="utf-8", newline="") as handle:
    rows = list(csv.DictReader(handle))

if not rows:
    print("\t".join(["0", total_epochs, "", "", "", "", "0", ""]))
    raise SystemExit(0)

def as_float(row, key):
    try:
        return float(row.get(key, "") or 0.0)
    except ValueError:
        return 0.0

def as_int(row, key):
    try:
        return int(float(row.get(key, "") or 0))
    except ValueError:
        return 0

best_row = max(rows, key=lambda row: (as_float(row, "metrics/mAP50-95(B)"), as_int(row, "epoch")))
last_row = rows[-1]

values = [
    str(as_int(last_row, "epoch")),
    str(total_epochs),
    last_row.get("metrics/precision(B)", ""),
    last_row.get("metrics/recall(B)", ""),
    last_row.get("metrics/mAP50(B)", ""),
    last_row.get("metrics/mAP50-95(B)", ""),
    str(as_int(best_row, "epoch")),
    best_row.get("metrics/mAP50-95(B)", ""),
]
print("\t".join(values))
PY
}

print_report() {
  local status="$1"
  local epoch="$2"
  local total_epochs="$3"
  local precision="$4"
  local recall="$5"
  local map50="$6"
  local map95="$7"
  local best_epoch="$8"
  local best_map95="$9"

  printf '[%s] %s | epoch %s/%s | P=%s R=%s | mAP50=%s mAP50-95=%s | best=%s@%s\n' \
    "$(date '+%F %T')" \
    "$status" \
    "$epoch" \
    "$total_epochs" \
    "${precision:-n/a}" \
    "${recall:-n/a}" \
    "${map50:-n/a}" \
    "${map95:-n/a}" \
    "${best_epoch:-n/a}" \
    "${best_map95:-n/a}"
}

RUN_DIR="$(resolve_run_dir "$PROJECT_REL" "$RUN_NAME" || true)"
if [[ -z "$RUN_DIR" ]]; then
  echo "[watch-progress] run directory not found for $RUN_NAME" >&2
  exit 1
fi

RESULTS_CSV="$RUN_DIR/results.csv"
TOTAL_EPOCHS="$(resolve_total_epochs "$RUN_DIR")"

echo "[watch-progress] project_root=$PROJECT_ROOT"
echo "[watch-progress] run_name=$RUN_NAME"
echo "[watch-progress] run_dir=$RUN_DIR"
echo "[watch-progress] interval=${INTERVAL}s"
echo

last_signature=""

while true; do
  if [[ ! -f "$RESULTS_CSV" ]]; then
    if run_is_active "$RUN_NAME"; then
      print_report "running" "0" "$TOTAL_EPOCHS" "" "" "" "" "0" ""
    else
      echo "[$(date '+%F %T')] stopped | results.csv not found yet"
      exit 1
    fi
  else
    snapshot="$(snapshot_metrics "$RESULTS_CSV" "$TOTAL_EPOCHS")"
    IFS=$'\t' read -r epoch total_epochs precision recall map50 map95 best_epoch best_map95 <<< "$snapshot"

    status="stopped"
    if run_is_active "$RUN_NAME"; then
      status="running"
    elif [[ -f "$RUN_DIR/weights/best.pt" ]]; then
      status="finished"
    fi

    signature="${status}|${epoch}|${precision}|${recall}|${map50}|${map95}|${best_epoch}|${best_map95}"
    if [[ "$signature" != "$last_signature" || "$RUN_ONCE" -eq 1 ]]; then
      print_report "$status" "$epoch" "$total_epochs" "$precision" "$recall" "$map50" "$map95" "$best_epoch" "$best_map95"
      last_signature="$signature"
    fi

    if [[ "$status" == "finished" || "$RUN_ONCE" -eq 1 ]]; then
      exit 0
    fi
  fi

  sleep "$INTERVAL"
done
