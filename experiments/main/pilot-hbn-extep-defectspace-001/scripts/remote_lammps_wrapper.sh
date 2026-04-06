#!/usr/bin/env bash
set -euo pipefail

REMOTE_HOST="${REMOTE_HOST:-rc@192.168.196.40}"
REMOTE_ROOT="${REMOTE_ROOT:-/home/rc/deepscientist/quest002/pilot-hbn-extep-defectspace-001}"
REMOTE_MPI_RANKS="${REMOTE_MPI_RANKS:-64}"
REMOTE_OMP_THREADS="${REMOTE_OMP_THREADS:-2}"
SSH_OPTS=(-o BatchMode=yes -o ConnectTimeout=10)

INPUT_FILE=""
while [ "$#" -gt 0 ]; do
  case "$1" in
    -in)
      INPUT_FILE="${2:-}"
      shift 2
      ;;
    *)
      shift
      ;;
  esac
done

if [ -z "$INPUT_FILE" ]; then
  echo "remote_lammps_wrapper.sh requires '-in <input_file>'" >&2
  exit 2
fi

CASE_DIR="$(pwd)"
CASE_NAME="$(basename "$CASE_DIR")"
REMOTE_CASE_DIR="$REMOTE_ROOT/$CASE_NAME"

ssh "${SSH_OPTS[@]}" "$REMOTE_HOST" "rm -rf '$REMOTE_CASE_DIR' && mkdir -p '$REMOTE_CASE_DIR'"
tar -cf - . | ssh "${SSH_OPTS[@]}" "$REMOTE_HOST" "tar -xf - -C '$REMOTE_CASE_DIR'"

ssh "${SSH_OPTS[@]}" "$REMOTE_HOST" "
  source /etc/profile >/dev/null 2>&1 || true
  cd '$REMOTE_CASE_DIR'
  module load mpi/openmpi-x86_64
  export OMP_NUM_THREADS='$REMOTE_OMP_THREADS'
  mpirun -np '$REMOTE_MPI_RANKS' lmp_openmpi -in '$INPUT_FILE' -pk omp '$REMOTE_OMP_THREADS' -sf omp | tee remote_smoke.stdout.log
  printf 'host=%s\npwd=%s\nmpi_ranks=%s\nomp_threads=%s\ninput_file=%s\n' \
    \"\$(hostname)\" \
    \"\$(pwd)\" \
    '$REMOTE_MPI_RANKS' \
    '$REMOTE_OMP_THREADS' \
    '$INPUT_FILE' > remote_run_meta.txt
"

ssh "${SSH_OPTS[@]}" "$REMOTE_HOST" "tar -cf - -C '$REMOTE_CASE_DIR' ." | tar -xf - -C "$CASE_DIR"
