#!/usr/bin/env bash
set -euo pipefail

REMOTE_HOST="${REMOTE_HOST:-rc@192.168.196.40}"
REMOTE_ROOT="${REMOTE_ROOT:-/home/rc/deepscientist/hbn-local-poc-20260406-remote-smoke}"
MPI_RANKS="${MPI_RANKS:-64}"
OMP_THREADS="${OMP_THREADS:-2}"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
INPUT_DIR="$SCRIPT_DIR/input"
OUTPUT_DIR="$SCRIPT_DIR/outputs"
REMOTE_CASE_DIR="$REMOTE_ROOT/sw_like_single"
SSH_OPTS=(-o BatchMode=yes -o ConnectTimeout=10)

mkdir -p "$OUTPUT_DIR"

ssh "${SSH_OPTS[@]}" "$REMOTE_HOST" "mkdir -p '$REMOTE_CASE_DIR'"
scp "${SSH_OPTS[@]}" \
  "$INPUT_DIR/minimize.in" \
  "$INPUT_DIR/BN.extep" \
  "$INPUT_DIR/hbn_with_defects_and_edges.data" \
  "$REMOTE_HOST:$REMOTE_CASE_DIR/"

ssh "${SSH_OPTS[@]}" "$REMOTE_HOST" "
  source /etc/profile >/dev/null 2>&1 || true
  cd '$REMOTE_CASE_DIR'
  module load mpi/openmpi-x86_64
  export OMP_NUM_THREADS='$OMP_THREADS'
  mpirun -np '$MPI_RANKS' lmp_openmpi -in minimize.in -pk omp '$OMP_THREADS' -sf omp | tee remote_smoke.stdout.log
  printf 'host=%s\npwd=%s\nmpi_ranks=%s\nomp_threads=%s\n' \"\$(hostname)\" \"\$(pwd)\" '$MPI_RANKS' '$OMP_THREADS' > remote_run_meta.txt
"

scp "${SSH_OPTS[@]}" \
  "$REMOTE_HOST:$REMOTE_CASE_DIR/hbn_extep_minimize.log" \
  "$REMOTE_HOST:$REMOTE_CASE_DIR/hbn_monolayer_minimized.data" \
  "$REMOTE_HOST:$REMOTE_CASE_DIR/remote_smoke.stdout.log" \
  "$REMOTE_HOST:$REMOTE_CASE_DIR/remote_run_meta.txt" \
  "$OUTPUT_DIR/"
