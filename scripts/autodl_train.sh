#!/usr/bin/env bash
set -euo pipefail

if [[ $# -lt 1 ]]; then
  echo "usage: bash scripts/autodl_train.sh <stage1|stage2_ca|stage2_cbam|stage3_varifocal|official>" >&2
  exit 1
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MODE="$1"

declare -A RUNNERS=(
  ["stage1"]="$SCRIPT_DIR/autodl_run_stage1.sh"
  ["stage2_ca"]="$SCRIPT_DIR/autodl_run_stage2_attention.sh"
  ["stage2_cbam"]="$SCRIPT_DIR/autodl_run_stage2_cbam.sh"
  ["stage3_varifocal"]="$SCRIPT_DIR/autodl_run_stage3_varifocal.sh"
  ["official"]="$SCRIPT_DIR/autodl_run_official.sh"
)

RUNNER="${RUNNERS[$MODE]:-}"
if [[ -z "$RUNNER" ]]; then
  echo "[autodl] unknown mode: $MODE" >&2
  echo "[autodl] supported modes: stage1 stage2_ca stage2_cbam stage3_varifocal official" >&2
  exit 1
fi

bash "$SCRIPT_DIR/autodl_doctor.sh"
bash "$RUNNER"
