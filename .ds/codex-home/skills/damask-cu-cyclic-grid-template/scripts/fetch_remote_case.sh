#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<USAGE
Usage:
  $(basename "$0") --case-dir REMOTE_CASE_DIR [--remote-host HOST] [--local-root DIR]
USAGE
}

remote_host="rc@192.168.196.40"
case_dir=""
local_root="$PWD"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --case-dir) case_dir="$2"; shift 2 ;;
    --remote-host) remote_host="$2"; shift 2 ;;
    --local-root) local_root="$2"; shift 2 ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown argument: $1" >&2; usage; exit 1 ;;
  esac
done

if [[ -z "$case_dir" ]]; then
  echo "--case-dir is required" >&2
  usage
  exit 1
fi

case_name="$(basename "$case_dir")"
dest="$local_root/server_results_local_${case_name}"
mkdir -p "$dest"

mapfile -t files < <(ssh "$remote_host" "cd '$case_dir' && find . -maxdepth 1 -type f \( -name '*.hdf5' -o -name '*.sta' -o -name 'run_*.log' -o -name '*.yaml' -o -name '*.vti' -o -name 'damask_grid.pid' \) -printf '%P\n' | sort")

if [[ ${#files[@]} -eq 0 ]]; then
  echo "No matching files found in $case_dir" >&2
  exit 1
fi

for rel in "${files[@]}"; do
  scp "$remote_host:$case_dir/$rel" "$dest/$rel"
done

echo "$dest"
