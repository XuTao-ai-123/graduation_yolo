#!/usr/bin/env bash
set -euo pipefail

DEFAULT_PROJECT_ROOT="/root/autodl-tmp/graduation_yolo"
DEFAULT_STANDARD_DATA_ROOT="/root/autodl-tmp/data/yolo_format"


resolve_project_root() {
  local candidate="${PROJECT_ROOT:-$DEFAULT_PROJECT_ROOT}"
  if [[ ! -d "$candidate" ]]; then
    echo "[autodl] project root not found: $candidate" >&2
    return 1
  fi
  echo "$candidate"
}


is_valid_dataset_root() {
  local root="$1"
  [[ -f "$root/dataset.yaml" ]] \
    && [[ -d "$root/train/images" ]] \
    && [[ -d "$root/train/labels" ]] \
    && [[ -d "$root/val/images" ]] \
    && [[ -d "$root/val/labels" ]] \
    && [[ -d "$root/test/images" ]] \
    && [[ -d "$root/test/labels" ]]
}


resolve_data_root() {
  local explicit_yaml="${DATA_YAML:-}"
  local explicit_root="${DATA_ROOT:-}"

  if [[ -n "$explicit_root" ]] && is_valid_dataset_root "$explicit_root"; then
    echo "$explicit_root"
    return 0
  fi

  if [[ -n "$explicit_yaml" ]]; then
    local yaml_dir
    yaml_dir="$(dirname "$explicit_yaml")"
    if is_valid_dataset_root "$yaml_dir"; then
      echo "$yaml_dir"
      return 0
    fi
  fi

  local candidates=(
    "/root/autodl-tmp/data/yolo_format"
    "/root/autodl-fs/yolo_format"
    "/root/autodl-fs/data/yolo_format"
    "/root/autodl-tmp/yolo_format"
  )

  local candidate
  for candidate in "${candidates[@]}"; do
    if is_valid_dataset_root "$candidate"; then
      echo "$candidate"
      return 0
    fi
  done

  echo "[autodl] no valid dataset root found." >&2
  echo "[autodl] checked:" >&2
  printf '  - %s\n' "${candidates[@]}" >&2
  echo "[autodl] expected layout: dataset.yaml + train/val/test each with images/labels" >&2
  return 1
}


resolve_data_yaml() {
  local data_root
  data_root="$(resolve_data_root)"
  echo "$data_root/dataset.yaml"
}


describe_dataset_root() {
  local root="$1"
  echo "[autodl] inspect dataset root: $root"
  for split in train val test; do
    local image_dir="$root/$split/images"
    local label_dir="$root/$split/labels"
    local image_count=-1
    local label_count=-1
    if [[ -d "$image_dir" ]]; then
      image_count="$(find "$image_dir" -maxdepth 1 -type f | wc -l)"
    fi
    if [[ -d "$label_dir" ]]; then
      label_count="$(find "$label_dir" -maxdepth 1 -type f -name '*.txt' | wc -l)"
    fi
    echo "[autodl]   $split -> images=$image_count labels=$label_count"
  done
}


candidate_data_sources() {
  local candidates=(
    "/root/autodl-tmp/data/yolo_format"
    "/root/autodl-fs/yolo_format"
    "/root/autodl-fs/data/yolo_format"
    "/root/autodl-tmp/yolo_format"
  )
  printf '%s\n' "${candidates[@]}"
}


print_runtime_layout() {
  local project_root="$1"
  local data_yaml="$2"
  echo "[autodl] project_root=$project_root"
  echo "[autodl] data_yaml=$data_yaml"
}
