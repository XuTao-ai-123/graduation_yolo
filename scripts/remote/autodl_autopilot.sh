#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "$SCRIPT_DIR/autodl_common.sh"

PROJECT_ROOT="$(resolve_project_root)"
PYTHON_BIN="$(resolve_python_bin)"

POLL_SEC="${POLL_SEC:-300}"
WAIT_RUN="${WAIT_RUN:-yolov8n_cbam_neck}"
WAIT_PROJECT="${WAIT_PROJECT:-models/core}"
NEXT_STAGE="${NEXT_STAGE:-stage4_bifpn}"
NEXT_RUN="${NEXT_RUN:-yolov8n_cbam_neck_bifpn}"
NEXT_PROJECT="${NEXT_PROJECT:-models/core}"
NEXT_POLICY="${NEXT_POLICY:-if_wait_run_viable}"
MIN_WAIT_MAP95="${MIN_WAIT_MAP95:-0.60}"
START_SYSTEM="${START_SYSTEM:-1}"
SYSTEM_PREFERRED_RUN="${SYSTEM_PREFERRED_RUN:-$WAIT_RUN}"
SUMMARY_PATH="${SUMMARY_PATH:-results/tables/experiment_summary.csv}"

mkdir -p "$PROJECT_ROOT/results/logs" "$PROJECT_ROOT/results/tables"

timestamp="$(date +%Y%m%d_%H%M%S)"
STATUS_PATH="${STATUS_PATH:-$PROJECT_ROOT/results/logs/autopilot_status_${timestamp}.md}"

cd "$PROJECT_ROOT"

log() {
  local message="$1"
  printf '[autopilot] %s %s\n' "$(date '+%F %T')" "$message"
}

append_status() {
  local message="$1"
  printf -- '- %s %s\n' "$(date '+%F %T')" "$message" >> "$STATUS_PATH"
}

write_status_header() {
  cat > "$STATUS_PATH" <<EOF
# AutoDL Autopilot Status

- started_at: $(date '+%F %T')
- project_root: \`$PROJECT_ROOT\`
- wait_run: \`$WAIT_RUN\`
- next_stage: \`$NEXT_STAGE\`
- next_run: \`$NEXT_RUN\`
- poll_sec: \`$POLL_SEC\`
- next_policy: \`$NEXT_POLICY\`
- min_wait_map95: \`$MIN_WAIT_MAP95\`

## Events

EOF
}

run_runtime_dir() {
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

run_results_csv() {
  local project_rel="$1"
  local run_name="$2"
  local run_dir=""
  run_dir="$(run_runtime_dir "$project_rel" "$run_name" || true)"
  if [[ -n "$run_dir" ]]; then
    echo "$run_dir/results.csv"
  fi
}

run_best_pt() {
  local project_rel="$1"
  local run_name="$2"
  local run_dir=""
  run_dir="$(run_runtime_dir "$project_rel" "$run_name" || true)"
  if [[ -n "$run_dir" ]]; then
    echo "$run_dir/weights/best.pt"
  fi
}

run_last_pt() {
  local project_rel="$1"
  local run_name="$2"
  local run_dir=""
  run_dir="$(run_runtime_dir "$project_rel" "$run_name" || true)"
  if [[ -n "$run_dir" ]]; then
    echo "$run_dir/weights/last.pt"
  fi
}

run_is_active() {
  local run_name="$1"
  pgrep -af "src/train.py" 2>/dev/null | grep -F -- "--name $run_name" >/dev/null 2>&1
}

run_is_complete() {
  local project_rel="$1"
  local run_name="$2"
  local results_csv=""
  local best_pt=""

  results_csv="$(run_results_csv "$project_rel" "$run_name" || true)"
  best_pt="$(run_best_pt "$project_rel" "$run_name" || true)"

  [[ -n "$results_csv" && -f "$results_csv" && -n "$best_pt" && -f "$best_pt" ]]
}

run_row_count() {
  local project_rel="$1"
  local run_name="$2"
  local results_csv=""

  results_csv="$(run_results_csv "$project_rel" "$run_name" || true)"
  if [[ -n "$results_csv" && -f "$results_csv" ]]; then
    wc -l < "$results_csv"
  else
    echo 0
  fi
}

run_epoch_and_best_map95() {
  local project_rel="$1"
  local run_name="$2"
  local results_csv=""

  results_csv="$(run_results_csv "$project_rel" "$run_name" || true)"
  if [[ -z "$results_csv" || ! -f "$results_csv" ]]; then
    echo "0,"
    return 0
  fi

  "$PYTHON_BIN" - "$results_csv" <<'PY'
import csv
import sys
from pathlib import Path

path = Path(sys.argv[1])
best_map95 = None
last_epoch = 0

with path.open("r", encoding="utf-8", newline="") as handle:
    for row in csv.DictReader(handle):
        try:
            epoch = int(float(row.get("epoch", "0") or 0))
        except ValueError:
            epoch = 0
        try:
            map95 = float(row.get("metrics/mAP50-95(B)", "") or 0.0)
        except ValueError:
            map95 = 0.0
        last_epoch = epoch
        if best_map95 is None or map95 > best_map95:
            best_map95 = map95

print(f"{last_epoch},{'' if best_map95 is None else best_map95:.5f}")
PY
}

summary_metric() {
  local run_name="$1"
  local field_name="$2"

  if [[ ! -f "$SUMMARY_PATH" ]]; then
    echo ""
    return 0
  fi

  "$PYTHON_BIN" - "$SUMMARY_PATH" "$run_name" "$field_name" <<'PY'
import csv
import sys
from pathlib import Path

summary_path = Path(sys.argv[1])
run_name = sys.argv[2]
field_name = sys.argv[3]

with summary_path.open("r", encoding="utf-8", newline="") as handle:
    for row in csv.DictReader(handle):
        if row.get("run_name") == run_name:
            print(row.get(field_name, ""))
            break
PY
}

refresh_evidence() {
  log "refreshing summary and comparison evidence"
  "$PYTHON_BIN" scripts/eval/refresh_local_evidence.py --project-root .
}

restart_system() {
  if [[ "$START_SYSTEM" != "1" ]]; then
    return 0
  fi

  local preferred_run="$1"
  log "restarting remote demo service with preferred run: $preferred_run"
  PREFERRED_RUN="$preferred_run" bash "$PROJECT_ROOT/scripts/remote/autodl_start_system.sh"
}

should_launch_next() {
  case "$NEXT_POLICY" in
    always)
      return 0
      ;;
    never)
      return 1
      ;;
    if_wait_run_viable)
      local pair=""
      local best_map95=""
      pair="$(run_epoch_and_best_map95 "$WAIT_PROJECT" "$WAIT_RUN")"
      best_map95="${pair#*,}"
      if [[ -z "$best_map95" ]]; then
        return 1
      fi
      "$PYTHON_BIN" - "$best_map95" "$MIN_WAIT_MAP95" <<'PY'
import sys
best_map95 = float(sys.argv[1])
threshold = float(sys.argv[2])
raise SystemExit(0 if best_map95 >= threshold else 1)
PY
      return $?
      ;;
    *)
      log "unknown NEXT_POLICY=$NEXT_POLICY, skip launching next stage"
      return 1
      ;;
  esac
}

launch_or_resume_next() {
  if run_is_active "$NEXT_RUN"; then
    log "next run already active: $NEXT_RUN"
    append_status "next run already active: \`$NEXT_RUN\`"
    return 0
  fi

  if run_is_complete "$NEXT_PROJECT" "$NEXT_RUN"; then
    log "next run already complete: $NEXT_RUN"
    append_status "next run already complete: \`$NEXT_RUN\`"
    return 0
  fi

  local last_pt=""
  last_pt="$(run_last_pt "$NEXT_PROJECT" "$NEXT_RUN" || true)"

  if [[ -n "$last_pt" && -f "$last_pt" ]]; then
    log "resuming existing next run from checkpoint: $last_pt"
    append_status "resuming \`$NEXT_RUN\` from \`$last_pt\`"
    bash "$PROJECT_ROOT/scripts/remote/autodl_resume_run_bg.sh" "$NEXT_RUN" "$last_pt"
    return 0
  fi

  log "launching next stage: $NEXT_STAGE"
  append_status "launching next stage \`$NEXT_STAGE\`"
  bash "$PROJECT_ROOT/scripts/remote/autodl_launch_stage_bg.sh" "$NEXT_STAGE"
}

compare_wait_and_next() {
  if [[ ! -f "$SUMMARY_PATH" ]]; then
    return 0
  fi

  local wait_map95=""
  local next_map95=""
  local wait_map50=""
  local next_map50=""
  local wait_precision=""
  local next_precision=""
  local wait_recall=""
  local next_recall=""

  wait_map95="$(summary_metric "$WAIT_RUN" "mAP50_95")"
  next_map95="$(summary_metric "$NEXT_RUN" "mAP50_95")"
  wait_map50="$(summary_metric "$WAIT_RUN" "mAP50")"
  next_map50="$(summary_metric "$NEXT_RUN" "mAP50")"
  wait_precision="$(summary_metric "$WAIT_RUN" "precision")"
  next_precision="$(summary_metric "$NEXT_RUN" "precision")"
  wait_recall="$(summary_metric "$WAIT_RUN" "recall")"
  next_recall="$(summary_metric "$NEXT_RUN" "recall")"

  if [[ -z "$wait_map95" || -z "$next_map95" ]]; then
    append_status "comparison skipped: missing summary rows for \`$WAIT_RUN\` or \`$NEXT_RUN\`"
    return 0
  fi

  append_status "comparison ready:"
  append_status "  - \`$WAIT_RUN\`: precision=$wait_precision recall=$wait_recall mAP50=$wait_map50 mAP50-95=$wait_map95"
  append_status "  - \`$NEXT_RUN\`: precision=$next_precision recall=$next_recall mAP50=$next_map50 mAP50-95=$next_map95"
}

wait_for_run_finish() {
  local project_rel="$1"
  local run_name="$2"

  log "waiting for run to finish: $run_name"
  append_status "waiting for \`$run_name\` to finish"

  while true; do
    local pair=""
    local epoch=""
    local best_map95=""
    local rows=""

    pair="$(run_epoch_and_best_map95 "$project_rel" "$run_name")"
    epoch="${pair%%,*}"
    best_map95="${pair#*,}"
    rows="$(run_row_count "$project_rel" "$run_name")"

    if run_is_active "$run_name"; then
      log "$run_name still running: rows=$rows last_epoch=$epoch best_mAP50_95=${best_map95:-n/a}"
      sleep "$POLL_SEC"
      continue
    fi

    if run_is_complete "$project_rel" "$run_name"; then
      log "$run_name finished: rows=$rows last_epoch=$epoch best_mAP50_95=${best_map95:-n/a}"
      append_status "\`$run_name\` finished with rows=$rows last_epoch=$epoch best_mAP50_95=${best_map95:-n/a}"
      break
    fi

    log "$run_name is not active but artifacts are incomplete; recheck after ${POLL_SEC}s"
    sleep "$POLL_SEC"
  done
}

write_status_header
log "autopilot started"
append_status "autopilot started"

wait_for_run_finish "$WAIT_PROJECT" "$WAIT_RUN"
refresh_evidence
restart_system "$SYSTEM_PREFERRED_RUN"

if should_launch_next; then
  append_status "next-stage policy passed"
  launch_or_resume_next
  wait_for_run_finish "$NEXT_PROJECT" "$NEXT_RUN"
  refresh_evidence
  compare_wait_and_next
  restart_system "$SYSTEM_PREFERRED_RUN"
else
  append_status "next-stage policy did not pass; skip \`$NEXT_STAGE\`"
fi

append_status "autopilot completed"
log "autopilot completed"
