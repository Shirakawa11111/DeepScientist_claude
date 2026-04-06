#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<USAGE
Usage:
  $(basename "$0") --cycles N [--omp N] [--remote-host HOST] [--remote-root DIR] [--cpu-offset N] [--kill-mesh]

Fixed template:
  geometry    = bundled 300 x 3 x 300 template
  material    = bundled validated Cu material template
  numerics    = N_iter_max = 300
  load cycle  = +0.00025 / -0.00025 / +0.00025
  N per cycle = 5 / 10 / 5
  f_out       = 100 / 100 / 5
USAGE
}

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
ASSET_DIR="$SKILL_DIR/assets/template_case"

cycles=""
omp=128
remote_host="rc@192.168.196.40"
remote_root="/home/rc/BO/Multi-physcial-coupled-field/sim"
cpu_offset=0
kill_mesh=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --cycles) cycles="$2"; shift 2 ;;
    --omp) omp="$2"; shift 2 ;;
    --remote-host) remote_host="$2"; shift 2 ;;
    --remote-root) remote_root="$2"; shift 2 ;;
    --cpu-offset) cpu_offset="$2"; shift 2 ;;
    --kill-mesh) kill_mesh=1; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown argument: $1" >&2; usage; exit 1 ;;
  esac
done

if [[ -z "$cycles" ]]; then
  echo "--cycles is required" >&2
  usage
  exit 1
fi

if (( cycles < 1 )); then
  echo "cycles must be >= 1" >&2
  exit 1
fi
if (( omp < 1 )); then
  echo "omp must be >= 1" >&2
  exit 1
fi
if (( cpu_offset < 0 )); then
  echo "cpu-offset must be >= 0" >&2
  exit 1
fi

for req in "$ASSET_DIR/geometry.vti" "$ASSET_DIR/material.yaml" "$ASSET_DIR/numerics.yaml"; do
  [[ -f "$req" ]] || { echo "Missing asset: $req" >&2; exit 1; }
done

TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT
LOAD_LOCAL="$TMP_DIR/load.yaml"
python3 "$SCRIPT_DIR/build_fixed_load.py" --cycles "$cycles" --output "$LOAD_LOCAL"

stamp="$(date +%Y%m%d_%H%M%S)"
case_name="cu_eq_user_300x3x300_c${cycles}_omp${omp}_${stamp}"
job_name="cu_eq_user_300x3x300_c${cycles}_omp${omp}"
case_dir="$remote_root/$case_name"
log_name="run_omp${omp}.log"
cpu_end=$((cpu_offset + omp - 1))

echo "Preparing remote case: $case_dir"
ssh "$remote_host" "mkdir -p '$case_dir'"
scp "$ASSET_DIR/geometry.vti" "$ASSET_DIR/material.yaml" "$ASSET_DIR/numerics.yaml" "$LOAD_LOCAL" "$remote_host:$case_dir/"

if (( kill_mesh )); then
  ssh "$remote_host" '
    pids=$(pgrep -f "^/home/rc/anaconda3/envs/damask302/bin/DAMASK_mesh" || true)
    if [[ -n "$pids" ]]; then
      kill $pids
    fi
  '
fi

ssh "$remote_host" "cd '$case_dir' && nohup env OMP_NUM_THREADS=$omp taskset -c ${cpu_offset}-${cpu_end} /home/rc/anaconda3/envs/damask302/bin/DAMASK_grid --geom geometry.vti --load load.yaml --material material.yaml --numerics numerics.yaml --jobname '$job_name' > '$log_name' 2>&1 < /dev/null & echo \$! > damask_grid.pid"

sleep 2
ssh "$remote_host" "echo CASE=$case_dir; echo JOB=$job_name; echo PID=\$(cat '$case_dir/damask_grid.pid'); echo LOG=$case_dir/$log_name; echo STA=$case_dir/$job_name.sta; echo HDF5=$case_dir/$job_name.hdf5; echo '== log tail =='; tail -n 20 '$case_dir/$log_name' || true"

echo
printf 'Watch log: ssh %s "tail -f %s/%s"\n' "$remote_host" "$case_dir" "$log_name"
printf 'Watch sta: ssh %s "watch -n 5 '\''tail -n 12 %s/%s.sta'\''"\n' "$remote_host" "$case_dir" "$job_name"
