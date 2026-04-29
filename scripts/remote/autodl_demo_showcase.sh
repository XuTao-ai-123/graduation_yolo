#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "$SCRIPT_DIR/autodl_common.sh"

PROJECT_ROOT="$(resolve_project_root)"
DATA_YAML="$(resolve_data_yaml)"

print_runtime_layout "$PROJECT_ROOT" "$DATA_YAML"
cd "$PROJECT_ROOT"

BASE_RUN="${BASE_RUN:-yolov8n_base3}"
ECA_RUN="${ECA_RUN:-yolov8n_eca_neck3}"
CA_RUN="${CA_RUN:-yolov8n_ca_neck}"
CBAM_RUN="${CBAM_RUN:-yolov8n_cbam_neck}"
VFL_RUN="${VFL_RUN:-yolov8n_varifocal3}"
BIFPN_RUN="${BIFPN_RUN:-yolov8n_cbam_neck_bifpn}"
YV5_RUN="${YV5_RUN:-yolov5s_baseline2}"
YV8S_RUN="${YV8S_RUN:-yolov8s_baseline2}"
SUMMARY="${SUMMARY:-results/tables/experiment_summary.csv}"

echo "[demo] refresh summary..."
python scripts/eval/summarize_runs.py \
  --runs-root models \
  --output "$SUMMARY"

run_exists() {
  local run_name="$1"
  grep -qE "^${run_name}," "$SUMMARY"
}

compare_if_exists() {
  local baseline="$1"
  local candidate="$2"
  local out="$3"
  if run_exists "$baseline" && run_exists "$candidate"; then
    python scripts/eval/compare_runs.py \
      --summary "$SUMMARY" \
      --baseline "$baseline" \
      --candidate "$candidate" \
      --output "$out"
  else
    echo "[demo] skip compare: missing run ($baseline or $candidate)"
  fi
}

echo
echo "[demo] key rows from summary:"
grep -E "^(${BASE_RUN}|${ECA_RUN}|${CA_RUN}|${CBAM_RUN}|${VFL_RUN}|${BIFPN_RUN})," "$SUMMARY" || true

echo
echo "[demo] generate comparison markdown files..."
compare_if_exists "$BASE_RUN" "$CBAM_RUN" "results/comparisons/compare_${BASE_RUN}_vs_${CBAM_RUN}.md"
compare_if_exists "$BASE_RUN" "$VFL_RUN" "results/comparisons/compare_${BASE_RUN}_vs_${VFL_RUN}.md"
compare_if_exists "$CBAM_RUN" "$VFL_RUN" "results/comparisons/compare_${CBAM_RUN}_vs_${VFL_RUN}.md"
compare_if_exists "$CBAM_RUN" "$BIFPN_RUN" "results/comparisons/compare_${CBAM_RUN}_vs_${BIFPN_RUN}.md"
compare_if_exists "$BASE_RUN" "$YV5_RUN" "results/comparisons/compare_${BASE_RUN}_vs_${YV5_RUN}.md"
compare_if_exists "$BASE_RUN" "$YV8S_RUN" "results/comparisons/compare_${BASE_RUN}_vs_${YV8S_RUN}.md"

echo
echo "[demo] quick conclusion template:"
if run_exists "$CBAM_RUN"; then
  echo "1) Attention branch completed: ${CBAM_RUN} is current mainline candidate."
fi
if run_exists "$VFL_RUN"; then
  echo "2) Varifocal branch completed: ${VFL_RUN} is currently a negative ablation and stays off-mainline."
fi
if run_exists "$BIFPN_RUN"; then
  echo "3) BiFPN branch exists: compare ${CBAM_RUN} vs ${BIFPN_RUN} for final mainline selection."
else
  echo "3) BiFPN branch pending: run stage4 and then compare against ${CBAM_RUN}."
fi
if run_exists "$YV5_RUN"; then
  echo "4) YOLOv5 baseline available for cross-family comparison."
fi
if run_exists "$YV8S_RUN"; then
  echo "5) YOLOv8s baseline available for cross-family comparison."
fi

if [[ "${DEMO_INFER:-0}" == "1" ]]; then
  echo
  echo "[demo] running one-image inference preview..."
  TEST_IMG="$(find "$(dirname "$DATA_YAML")/test/images" -type f | head -n 1 || true)"
  if [[ -n "${TEST_IMG}" ]]; then
    WEIGHTS="$(find models -path "*/${CBAM_RUN}/weights/best.pt" -type f 2>/dev/null | head -n 1)"
    if [[ -f "$WEIGHTS" ]]; then
      python src/infer.py \
        --weights "$WEIGHTS" \
        --source "$TEST_IMG" \
        --imgsz 640 \
        --conf 0.25 \
        --iou 0.7 \
        --device 0 \
        --save \
        --project results/inference \
        --name demo_infer_${CBAM_RUN}
    else
      echo "[demo] skip infer: missing weights for $CBAM_RUN"
    fi
  else
    echo "[demo] skip infer: no test image found"
  fi
fi

echo
echo "[demo] done."
