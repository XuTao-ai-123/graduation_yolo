#!/usr/bin/env bash
set -euo pipefail

ARCHIVE_PATH="${1:-/root/autodl-fs/yolo_format_v5.tar}"
TARGET_ROOT="${2:-/root/autodl-tmp/data/yolo_format_v5}"
TMP_ROOT="${TARGET_ROOT}.tmp_unpack"

if [[ ! -f "$ARCHIVE_PATH" ]]; then
  echo "[unpack] archive not found: $ARCHIVE_PATH" >&2
  exit 1
fi

mkdir -p "$(dirname "$TARGET_ROOT")"
rm -rf "$TARGET_ROOT"
rm -rf "$TMP_ROOT"
mkdir -p "$TMP_ROOT"

echo "[unpack] archive=$ARCHIVE_PATH"
echo "[unpack] target=$TARGET_ROOT"

case "$ARCHIVE_PATH" in
  *.zip)
    unzip -q "$ARCHIVE_PATH" -d "$TMP_ROOT"
    ;;
  *.tar)
    tar -xf "$ARCHIVE_PATH" -C "$TMP_ROOT"
    ;;
  *.tar.gz|*.tgz)
    tar -xzf "$ARCHIVE_PATH" -C "$TMP_ROOT"
    ;;
  *)
    echo "[unpack] unsupported archive format: $ARCHIVE_PATH" >&2
    exit 1
    ;;
esac

if [[ -f "$TMP_ROOT/dataset.yaml" ]]; then
  mv "$TMP_ROOT" "$TARGET_ROOT"
else
  nested_root="$(find "$TMP_ROOT" -mindepth 1 -maxdepth 2 -type f -name dataset.yaml | head -n 1 | xargs -r dirname || true)"
  if [[ -n "$nested_root" && -f "$nested_root/dataset.yaml" ]]; then
    mkdir -p "$TARGET_ROOT"
    shopt -s dotglob nullglob
    mv "$nested_root"/* "$TARGET_ROOT"/
    shopt -u dotglob nullglob
    rm -rf "$TMP_ROOT"
  else
    echo "[unpack] dataset.yaml missing after extraction" >&2
    find "$TMP_ROOT" -maxdepth 3 | head -n 40 >&2 || true
    exit 1
  fi
fi

if [[ -f "$TARGET_ROOT/dataset.yaml" ]]; then
  echo "[unpack] dataset ready"
else
  echo "[unpack] dataset.yaml missing after unzip" >&2
  exit 1
fi

find "$TARGET_ROOT" -maxdepth 2 -type d | sort | head -n 20
