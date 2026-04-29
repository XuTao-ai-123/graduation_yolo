#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "$SCRIPT_DIR/autodl_common.sh"

TARGET_ROOT="${TARGET_ROOT:-$DEFAULT_STANDARD_DATA_ROOT}"
SOURCE_ROOT="${SOURCE_ROOT:-}"

if [[ -n "$SOURCE_ROOT" ]]; then
  if ! is_valid_dataset_root "$SOURCE_ROOT"; then
    echo "[autodl] SOURCE_ROOT is not a valid dataset root: $SOURCE_ROOT" >&2
    describe_dataset_root "$SOURCE_ROOT" || true
    exit 1
  fi
else
  while IFS= read -r candidate; do
    if [[ "$candidate" == "$TARGET_ROOT" ]]; then
      continue
    fi
    if is_valid_dataset_root "$candidate"; then
      SOURCE_ROOT="$candidate"
      break
    fi
  done < <(candidate_data_sources)
fi

if [[ -z "$SOURCE_ROOT" ]]; then
  echo "[autodl] no valid dataset source found to restore from." >&2
  echo "[autodl] checked candidates:" >&2
  while IFS= read -r candidate; do
    echo "  - $candidate" >&2
    if [[ -d "$candidate" ]]; then
      describe_dataset_root "$candidate" >&2 || true
    fi
  done < <(candidate_data_sources)
  exit 1
fi

echo "[autodl] restoring dataset"
echo "[autodl] source_root=$SOURCE_ROOT"
echo "[autodl] target_root=$TARGET_ROOT"

mkdir -p "$(dirname "$TARGET_ROOT")"
rm -rf "$TARGET_ROOT"
cp -a "$SOURCE_ROOT" "$TARGET_ROOT"

if ! is_valid_dataset_root "$TARGET_ROOT"; then
  echo "[autodl] restore finished, but target layout is still invalid." >&2
  describe_dataset_root "$TARGET_ROOT" >&2 || true
  exit 1
fi

echo "[autodl] dataset restore completed successfully."
describe_dataset_root "$TARGET_ROOT"
