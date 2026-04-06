#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<USAGE
Usage:
  $(basename "$0") --case-dir REMOTE_CASE_DIR --jobname JOBNAME [--remote-host HOST] [--interval SEC] [--mode status|log]
USAGE
}

remote_host="rc@192.168.196.40"
case_dir=""
jobname=""
interval=5
mode="status"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --case-dir) case_dir="$2"; shift 2 ;;
    --jobname) jobname="$2"; shift 2 ;;
    --remote-host) remote_host="$2"; shift 2 ;;
    --interval) interval="$2"; shift 2 ;;
    --mode) mode="$2"; shift 2 ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown argument: $1" >&2; usage; exit 1 ;;
  esac
done

if [[ -z "$case_dir" || -z "$jobname" ]]; then
  echo "--case-dir and --jobname are required" >&2
  usage
  exit 1
fi

if [[ "$mode" == "log" ]]; then
  ssh "$remote_host" "cd '$case_dir' && tail -f run_omp*.log"
  exit 0
fi

while true; do
  clear
  date
  ssh "$remote_host" "echo '== ps =='; pgrep -af '$jobname' || true; echo '== sta =='; if [[ -f '$case_dir/$jobname.sta' ]]; then tail -n 12 '$case_dir/$jobname.sta'; else echo 'sta not yet created'; fi; echo '== log =='; tail -n 12 '$case_dir'/run_omp*.log 2>/dev/null || echo 'log not yet created'"
  sleep "$interval"
done
