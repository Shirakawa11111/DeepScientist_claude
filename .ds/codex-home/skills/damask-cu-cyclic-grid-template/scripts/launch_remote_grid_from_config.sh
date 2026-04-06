#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<USAGE
Usage:
  $(basename "$0") --config CASE_CONFIG.yaml [--kill-mesh] [--out-root DIR]
USAGE
}

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DAMASK_PY="/Users/bojingkai/Desktop/单晶铜拉伸模拟/damask-3.0.2/python"
if [[ -x "/opt/homebrew/anaconda3/bin/python" ]]; then
  PYTHON_BIN="/opt/homebrew/anaconda3/bin/python"
else
  PYTHON_BIN="python3"
fi

config=""
out_root=""
kill_mesh=0
while [[ $# -gt 0 ]]; do
  case "$1" in
    --config) config="$2"; shift 2 ;;
    --out-root) out_root="$2"; shift 2 ;;
    --kill-mesh) kill_mesh=1; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown argument: $1" >&2; usage; exit 1 ;;
  esac
done

if [[ -z "$config" ]]; then
  echo "--config is required" >&2
  usage
  exit 1
fi

build_cmd=("$PYTHON_BIN" "$SCRIPT_DIR/build_case_from_config.py" --config "$config" --emit shell)
if [[ -n "$out_root" ]]; then
  build_cmd+=(--out-root "$out_root")
fi

eval "$(PYTHONPATH="$DAMASK_PY${PYTHONPATH:+:$PYTHONPATH}" "${build_cmd[@]}")"

remote_case_dir="$REMOTE_ROOT/$CASE_ID"
log_name="run_omp${OMP_THREADS}.log"
cpu_end=$((CPU_OFFSET + OMP_THREADS - 1))

echo "Uploading $LOCAL_CASE_DIR -> $remote_case_dir"
ssh "$REMOTE_HOST" "mkdir -p '$remote_case_dir'"
scp "$LOCAL_CASE_DIR/geometry.vti" "$LOCAL_CASE_DIR/material.yaml" "$LOCAL_CASE_DIR/numerics.yaml" "$LOCAL_CASE_DIR/load.yaml" "$LOCAL_CASE_DIR/case_config.yaml" "$LOCAL_CASE_DIR/case_manifest.json" "$REMOTE_HOST:$remote_case_dir/"

if (( kill_mesh )); then
  ssh "$REMOTE_HOST" '
    pids=$(pgrep -f "^/home/rc/anaconda3/envs/damask302/bin/DAMASK_mesh" || true)
    if [[ -n "$pids" ]]; then
      kill $pids
    fi
  '
fi

ssh "$REMOTE_HOST" "cd '$remote_case_dir' && nohup env OMP_NUM_THREADS=$OMP_THREADS taskset -c ${CPU_OFFSET}-${cpu_end} '$DAMASK_GRID_BIN' --geom geometry.vti --load load.yaml --material material.yaml --numerics numerics.yaml --jobname '$JOBNAME' > '$log_name' 2>&1 < /dev/null & echo \$! > damask_grid.pid"

sleep 2
ssh "$REMOTE_HOST" "echo LOCAL_CASE=$LOCAL_CASE_DIR; echo REMOTE_CASE=$remote_case_dir; echo JOB=$JOBNAME; echo PID=\$(cat '$remote_case_dir/damask_grid.pid'); echo LOG=$remote_case_dir/$log_name; echo STA=$remote_case_dir/$JOBNAME.sta; echo HDF5=$remote_case_dir/$JOBNAME.hdf5; echo '== log tail =='; tail -n 20 '$remote_case_dir/$log_name' || true"
