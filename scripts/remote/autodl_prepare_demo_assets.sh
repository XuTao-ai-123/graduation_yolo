#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "$SCRIPT_DIR/autodl_common.sh"

PROJECT_ROOT="$(resolve_project_root)"
cd "$PROJECT_ROOT"

SUMMARY="${SUMMARY:-results/tables/experiment_summary.csv}"
DATE_TAG="${DATE_TAG:-$(date +%F)}"
ASSET_ROOT="${ASSET_ROOT:-results/demo_assets_${DATE_TAG}}"

BASE_RUN="${BASE_RUN:-yolov8n_base3}"
ECA_RUN="${ECA_RUN:-yolov8n_eca_neck3}"
CA_RUN="${CA_RUN:-yolov8n_ca_neck}"
CBAM_RUN="${CBAM_RUN:-yolov8n_cbam_neck}"
VFL_RUN="${VFL_RUN:-yolov8n_varifocal3}"
BIFPN_RUN="${BIFPN_RUN:-yolov8n_cbam_neck_bifpn}"
YV5_RUN="${YV5_RUN:-yolov5s_baseline2}"
YV8S_RUN="${YV8S_RUN:-yolov8s_baseline2}"

RUN_LIST=(
  "$BASE_RUN"
  "$ECA_RUN"
  "$CA_RUN"
  "$CBAM_RUN"
  "$VFL_RUN"
  "$BIFPN_RUN"
  "$YV5_RUN"
  "$YV8S_RUN"
)

echo "[demo-assets] project_root=$PROJECT_ROOT"
echo "[demo-assets] output_dir=$ASSET_ROOT"
mkdir -p "$ASSET_ROOT"/{summary,comparisons,runs}

echo "[demo-assets] refresh summary..."
python scripts/eval/summarize_runs.py \
  --runs-root models \
  --output "$SUMMARY"

if [[ -f "$SUMMARY" ]]; then
  cp -f "$SUMMARY" "$ASSET_ROOT/summary/"
fi

copy_if_exists() {
  local src="$1"
  local dst="$2"
  if [[ -f "$src" ]]; then
    cp -f "$src" "$dst"
    return 0
  fi
  return 1
}

echo "[demo-assets] collect comparison markdown files..."
for f in results/comparisons/compare_*.md; do
  [[ -f "$f" ]] || continue
  cp -f "$f" "$ASSET_ROOT/comparisons/"
done

echo "[demo-assets] collect key run figures..."
for run_name in "${RUN_LIST[@]}"; do
  run_dir="$(find models -maxdepth 2 -type d -name "${run_name}" 2>/dev/null | head -n 1)"
  [[ -n "$run_dir" && -d "$run_dir" ]] || {
    echo "  - skip missing run: $run_name"
    continue
  }

  dst_dir="$ASSET_ROOT/runs/$run_name"
  mkdir -p "$dst_dir"

  copied=0
  for img in \
    results.png \
    PR_curve.png \
    P_curve.png \
    R_curve.png \
    F1_curve.png \
    confusion_matrix.png \
    confusion_matrix_normalized.png \
    labels.jpg \
    labels_correlogram.jpg \
    val_batch0_labels.jpg \
    val_batch0_pred.jpg \
    val_batch1_labels.jpg \
    val_batch1_pred.jpg \
    val_batch2_labels.jpg \
    val_batch2_pred.jpg; do
    if copy_if_exists "$run_dir/$img" "$dst_dir/"; then
      copied=$((copied + 1))
    fi
  done

  copy_if_exists "$run_dir/weights/best.pt" "$dst_dir/" || true
  copy_if_exists "$run_dir/experiment_meta.yaml" "$dst_dir/" || true
  copy_if_exists "$run_dir/results.csv" "$dst_dir/" || true
  copy_if_exists "$run_dir/args.yaml" "$dst_dir/" || true

  echo "  - $run_name: copied ${copied} figure(s)"
done

echo "[demo-assets] write checklist..."
cat > "$ASSET_ROOT/README.txt" <<EOF
Demo asset bundle generated at: $(date '+%F %T')

Includes:
1) summary/experiment_summary.csv
2) comparisons/compare_*.md
3) runs/<run_name>/ key figures and metadata

Recommended for presentation:
- summary/experiment_summary.csv
- comparisons/compare_${BASE_RUN}_vs_${CBAM_RUN}.md
- comparisons/compare_${CBAM_RUN}_vs_${BIFPN_RUN}.md
- comparisons/compare_${BASE_RUN}_vs_${VFL_RUN}.md
- runs/${CBAM_RUN}/results.png
- runs/${BIFPN_RUN}/results.png
EOF

echo
echo "[demo-assets] done."
echo "[demo-assets] output: $ASSET_ROOT"
