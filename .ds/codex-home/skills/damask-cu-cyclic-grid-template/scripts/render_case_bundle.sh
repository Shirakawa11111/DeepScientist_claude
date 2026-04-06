#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export MPLCONFIGDIR="${MPLCONFIGDIR:-/tmp/mplcache_codex}"
mkdir -p "$MPLCONFIGDIR"

DAMASK_PY="/Users/bojingkai/Desktop/单晶铜拉伸模拟/damask-3.0.2/python"
if [[ -d "$DAMASK_PY" ]]; then
  export PYTHONPATH="$DAMASK_PY${PYTHONPATH:+:$PYTHONPATH}"
fi

if [[ -n "${PYTHON_BIN:-}" ]]; then
  python_bin="$PYTHON_BIN"
elif [[ -x "/opt/homebrew/anaconda3/bin/python" ]]; then
  python_bin="/opt/homebrew/anaconda3/bin/python"
else
  python_bin="python3"
fi

exec "$python_bin" "$SCRIPT_DIR/render_fixed_bundle.py" "$@"
