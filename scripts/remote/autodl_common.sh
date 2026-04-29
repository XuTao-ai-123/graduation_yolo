#!/usr/bin/env bash
set -euo pipefail

DEFAULT_PROJECT_ROOT="/root/autodl-tmp/graduation_yolo"
DEFAULT_STANDARD_DATA_ROOT="/root/autodl-tmp/data/yolo_format_v5"
DEFAULT_PERSIST_ROOT="/root/autodl-fs/graduation_yolo_persist"


resolve_project_root() {
  local candidate="${PROJECT_ROOT:-$DEFAULT_PROJECT_ROOT}"
  if [[ ! -d "$candidate" ]]; then
    echo "[autodl] project root not found: $candidate" >&2
    return 1
  fi
  echo "$candidate"
}


resolve_persist_root() {
  local candidate="${PERSIST_ROOT:-$DEFAULT_PERSIST_ROOT}"
  mkdir -p "$candidate"
  echo "$candidate"
}


normalize_relative_path() {
  local path="${1:-}"
  path="${path#./}"
  while [[ "$path" == /* ]]; do
    path="${path#/}"
  done
  echo "$path"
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
    "/root/autodl-tmp/data/yolo_format_v5"
    "/root/autodl-fs/yolo_format_v5"
    "/root/autodl-fs/data/yolo_format_v5"
    "/root/autodl-tmp/yolo_format_v5"
    "/root/autodl-tmp/data/yolo_format_v3"
    "/root/autodl-fs/yolo_format_v3"
    "/root/autodl-fs/data/yolo_format_v3"
    "/root/autodl-tmp/yolo_format_v3"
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
    "/root/autodl-tmp/data/yolo_format_v5"
    "/root/autodl-fs/yolo_format_v5"
    "/root/autodl-fs/data/yolo_format_v5"
    "/root/autodl-tmp/yolo_format_v5"
    "/root/autodl-tmp/data/yolo_format_v3"
    "/root/autodl-fs/yolo_format_v3"
    "/root/autodl-fs/data/yolo_format_v3"
    "/root/autodl-tmp/yolo_format_v3"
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


runtime_run_dir_from_project_name() {
  local project_rel
  project_rel="$(normalize_relative_path "${1:-}")"
  local run_name="${2:-}"
  local project_root
  project_root="$(resolve_project_root)"

  if [[ -z "$project_rel" || -z "$run_name" ]]; then
    echo "[autodl] project_rel and run_name are required to resolve a runtime run dir." >&2
    return 1
  fi

  echo "$project_root/runs/detect/$project_rel/$run_name"
}


find_runtime_run_dir_by_name() {
  local run_name="${1:-}"
  local project_root
  project_root="$(resolve_project_root)"

  if [[ -z "$run_name" ]]; then
    return 0
  fi

  find "$project_root/runs/detect" -type d -name "$run_name" -printf '%T@ %p\n' 2>/dev/null \
    | sort -nr \
    | awk 'NR==1{sub(/^[^ ]+ /, ""); print; exit}'
}


persist_path_for_runtime_path() {
  local runtime_path="${1:-}"
  local project_root
  local persist_root
  local relative_path=""

  project_root="$(resolve_project_root)"
  persist_root="$(resolve_persist_root)"

  if [[ -z "$runtime_path" ]]; then
    echo "[autodl] runtime path is required." >&2
    return 1
  fi

  if [[ "$runtime_path" == "$project_root" ]]; then
    echo "$persist_root"
    return 0
  fi

  if [[ "$runtime_path" == "$project_root/"* ]]; then
    relative_path="${runtime_path#$project_root/}"
    echo "$persist_root/$relative_path"
    return 0
  fi

  echo "$persist_root/external/$(basename "$runtime_path")"
}


persist_run_dir_from_runtime_dir() {
  persist_path_for_runtime_path "$1"
}


find_persisted_run_dir_by_name() {
  local run_name="${1:-}"
  local persist_root
  persist_root="$(resolve_persist_root)"

  if [[ -z "$run_name" ]]; then
    return 0
  fi

  find "$persist_root/runs/detect" -type d -name "$run_name" -printf '%T@ %p\n' 2>/dev/null \
    | sort -nr \
    | awk 'NR==1{sub(/^[^ ]+ /, ""); print; exit}'
}


copy_file_if_present() {
  local src="${1:-}"
  local dest="${2:-}"

  if [[ -f "$src" ]]; then
    mkdir -p "$(dirname "$dest")"
    cp -pf "$src" "$dest"
  fi
}


copy_tree_contents() {
  local src="${1:-}"
  local dest="${2:-}"

  if [[ -d "$src" ]]; then
    mkdir -p "$dest"
    cp -a "$src/." "$dest/"
  fi
}


resolve_python_bin() {
  local candidates=(
    "${PYTHON_BIN:-}"
    "/root/miniconda3/bin/python"
    "/root/miniconda3/envs/base/bin/python"
    "$(command -v python 2>/dev/null || true)"
    "$(command -v python3 2>/dev/null || true)"
    "/usr/bin/python3"
  )

  local candidate
  for candidate in "${candidates[@]}"; do
    if [[ -n "$candidate" && -x "$candidate" ]]; then
      echo "$candidate"
      return 0
    fi
  done

  echo "[autodl] no usable python interpreter found." >&2
  return 1
}
