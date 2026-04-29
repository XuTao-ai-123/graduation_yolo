#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "$SCRIPT_DIR/autodl_common.sh"

PROJECT_ROOT="$(resolve_project_root)"
cd "$PROJECT_ROOT"

export PYTHONPATH="$PROJECT_ROOT:${PYTHONPATH:-}"

HOST="${HOST:-127.0.0.1}"
PORT="${PORT:-8090}"
DEVICE="${DEVICE:-cuda:0}"
IMGSZ="${IMGSZ:-896}"
LOG_PATH="${LOG_PATH:-$PROJECT_ROOT/results/logs/frontend8090.log}"
PREFERRED_RUN="${PREFERRED_RUN:-yolov8n_cbam_neck}"

pick_python() {
  local candidate=""
  for candidate in \
    "${PYTHON_BIN:-}" \
    /root/miniconda3/bin/python \
    "$(command -v python3 2>/dev/null || true)" \
    "$(command -v python 2>/dev/null || true)"; do
    if [[ -n "$candidate" && -x "$candidate" ]]; then
      echo "$candidate"
      return 0
    fi
  done
  return 1
}

PYTHON_BIN="$(pick_python || true)"

if [[ -z "$PYTHON_BIN" ]]; then
  echo "[frontend] no usable python interpreter found" >&2
  exit 127
fi

pick_weights() {
  local preferred=""
  local latest=""

  preferred="$PROJECT_ROOT/models/core/$PREFERRED_RUN/weights/best.pt"
  if [[ -f "$preferred" ]]; then
    echo "$preferred"
    return 0
  fi

  preferred="$PROJECT_ROOT/models/ablation/$PREFERRED_RUN/weights/best.pt"
  if [[ -f "$preferred" ]]; then
    echo "$preferred"
    return 0
  fi

  latest="$(find "$PROJECT_ROOT/models/core" -type f -path '*/weights/best.pt' -printf '%T@ %p\n' 2>/dev/null \
    | sort -nr \
    | awk 'NR==1{print $2}')"

  if [[ -n "$latest" && -f "$latest" ]]; then
    echo "$latest"
    return 0
  fi

  latest="$(find "$PROJECT_ROOT/models" -type f -path '*/weights/best.pt' -printf '%T@ %p\n' 2>/dev/null \
    | sort -nr \
    | awk 'NR==1{print $2}')"

  if [[ -n "$latest" && -f "$latest" ]]; then
    echo "$latest"
    return 0
  fi

  echo "$PROJECT_ROOT/models/pretrained/yolov8n.pt"
}

WEIGHTS="${WEIGHTS:-$(pick_weights)}"

if [[ ! -f "$WEIGHTS" ]]; then
  echo "[frontend] weights not found: $WEIGHTS" >&2
  exit 1
fi

mkdir -p "$PROJECT_ROOT/results" "$PROJECT_ROOT/results/logs"

if pgrep -af "serve_local.py" >/dev/null 2>&1; then
  pkill -f "serve_local.py" || true
  sleep 1
fi

port_ready() {
  if command -v ss >/dev/null 2>&1; then
    ss -lntp 2>/dev/null | grep -q ":$PORT "
    return $?
  fi
  if command -v curl >/dev/null 2>&1; then
    curl -fsS --max-time 2 "http://$HOST:$PORT/api/health" >/dev/null 2>&1
    return $?
  fi
  return 1
}

echo "[frontend] project_root=$PROJECT_ROOT"
echo "[frontend] weights=$WEIGHTS"
echo "[frontend] python_bin=$PYTHON_BIN"
echo "[frontend] log_path=$LOG_PATH"

nohup "$PYTHON_BIN" "$PROJECT_ROOT/frontend/serve_local.py" \
  --host "$HOST" \
  --port "$PORT" \
  --infer \
  --device "$DEVICE" \
  --imgsz "$IMGSZ" \
  --weights "$WEIGHTS" \
  >"$LOG_PATH" 2>&1 &

SERVER_PID=$!
echo "[frontend] pid=$SERVER_PID"

for _ in $(seq 1 12); do
  if port_ready; then
    if command -v ss >/dev/null 2>&1; then
      ss -lntp 2>/dev/null | grep ":$PORT " || true
    fi
    if command -v curl >/dev/null 2>&1; then
      curl -sS --max-time 3 "http://$HOST:$PORT/api/health" || true
    fi
    tail -n 40 "$LOG_PATH" || true
    exit 0
  fi
  sleep 1
done

echo "[frontend] service failed to listen on port $PORT" >&2
ps -fp "$SERVER_PID" 2>/dev/null || true
tail -n 120 "$LOG_PATH" || true
exit 1
