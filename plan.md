# PLAN

## 1. Core Contract

- quest goal:
  - build a trustworthy h-BN migration baseline from the existing imported local project artifacts before later idea selection and implementation
- user's core requirements:
  - reuse the existing h-BN case artifacts before rebuilding
  - keep durable outputs inside this quest root
  - use the user-provided remote server route when it is the cheapest trustworthy way to validate the LAMMPS command path
  - preserve explicit metrics, provenance, and reasons for each baseline decision
- non-negotiable user constraints:
  - do not open the baseline gate without real verification evidence
  - do not keep durable verification state only in external directories or chat
  - avoid repeated local reruns of the same slow Python import path when a narrower direct LAMMPS validation is available
- chosen baseline route:
  - import the existing baseline candidate and run one targeted remote smoke verification of the h-BN ExTeP minimization path
- baseline id:
  - `hbn-local-poc-20260406`
- variant id:
  - `sw_bn_like_single`
- source paper:
  - pending later literature pass; not required for this fast-path command validation
- source repo:
  - local worktree `/Users/bojingkai/Desktop/20250612-2`
  - origin URL `https://github.com/Shirakawa11111/Multi-scale-simulation.git`
  - user-supplied repo URL `https://github.com/Shirakawa11111/Multiscale-simulation-of-h-BN-migration.git` was not reachable during earlier audit
- source commit / version / tag:
  - `749d5cd4e1e1d2945035a2bfe935b4476ae3bdf6`
- task:
  - verify that the h-BN ExTeP minimization input for the `sw_like_single` case runs cleanly on the remote MPI server without relying on the slow Python workflow wrapper
- dataset / split:
  - imported smoke case `sw_like_single`
  - h-BN 30x30 supercell with one SW-like event
- metric contract:
  - canonical required metrics remain the imported contract in `baselines/imported/hbn-local-poc-20260406/json/metric_contract.json`
  - this smoke specifically verifies the minimization command path, required result files, and compatibility of the staged h-BN inputs with remote `lmp_openmpi`
- expected command path:
  - stage quest-local copies of `minimize.in`, `BN.extep`, and `hbn_with_defects_and_edges.data`
  - sync them to the remote case directory
  - run `module load mpi/openmpi-x86_64`
  - run `OMP_NUM_THREADS=2 mpirun -np 64 lmp_openmpi -in minimize.in -pk omp 2 -sf omp`
- expected outputs:
  - local quest verification package under `baselines/local/hbn-local-poc-20260406-remote-smoke/`
  - mirrored run outputs:
    - `outputs/hbn_extep_minimize.log`
    - `outputs/hbn_monolayer_minimized.data`
    - `outputs/remote_smoke.stdout.log`
    - `outputs/remote_run_meta.txt`
- acceptance condition:
  - remote run exits successfully
  - `hbn_extep_minimize.log` is produced and does not report a LAMMPS read / pair / minimize failure
  - `hbn_monolayer_minimized.data` is produced
  - the result can be written into a verification note that justifies replacing the old stalled local smoke route
- cheapest fallback:
  - if the remote module route fails, run the same staged input package through a direct local `lmp_*` executable without the Python workflow wrapper, then decide whether the baseline stays blocked or repaired

## 2. Execution Path

- working directory:
  - local: `baselines/local/hbn-local-poc-20260406-remote-smoke/`
  - remote: `/home/rc/deepscientist/hbn-local-poc-20260406-remote-smoke/sw_like_single`
- environment plan:
  - no Python environment for the smoke
  - remote shell uses `/etc/profile` plus `module load mpi/openmpi-x86_64`
- required downloads:
  - none
- hardware assumptions:
  - remote host `nanolab2023`
  - `128` CPUs available
  - execute with `64` MPI ranks and `2` OpenMP threads as supplied by the user
- smoke test needed:
  - yes
- smoke command:
  - `OMP_NUM_THREADS=2 mpirun -np 64 lmp_openmpi -in minimize.in -pk omp 2 -sf omp`
- main validation or run command:
  - same as smoke command for this fast-path verification
- expected runtime / budget:
  - short smoke; treat `10` minutes as the normal upper bound before escalation
- durable log path:
  - `baselines/local/hbn-local-poc-20260406-remote-smoke/outputs/`
- verification targets:
  - remote executable path works
  - staged h-BN input files are sufficient
  - minimization completes and writes the minimized data file
- fastest failure signal:
  - missing remote module / binary
  - missing staged input file
  - LAMMPS `read_data`, `pair_coeff`, or minimization failure in the log

## 3. Risks And Revision

- main risks:
  - this smoke validates only the direct LAMMPS minimization subset, not the full Python workflow and tensile post-processing path
  - the imported baseline metrics remain partly audit-derived until the new verification note is written
  - relative-path mistakes between staged files and the remote working directory can waste a run
- when to escalate from fast path to full audit:
  - if the remote smoke fails after one path-corrected retry
  - if required output files are missing even though the command launches
  - if the smoke passes but still does not reduce trust on the baseline comparison contract enough to open the gate
- revision note:
  - this plan replaces the earlier local Python slow-start smoke route with a narrower remote LAMMPS smoke route because the user supplied a concrete HPC command path and the direct minimization input is already present in the imported case package

## 4. Optional Expansion

- safe efficiency levers to try first:
  - keep the input limited to the existing `sw_like_single` case
  - reuse the direct `lmp_openmpi` binary instead of the heavier Python wrapper
  - preserve the user-supplied `64 x 2` MPI/OMP layout for the first remote pass
- health signals that justify continued monitoring rather than intervention:
  - remote stdout advances past input parsing and minimization setup
  - log files grow and the minimized data file appears
- conditions that require plan revision or kill-and-relaunch:
  - remote path mismatch
  - missing required input files
  - repeated identical LAMMPS failure after one corrected retry
- repo summary in `1-3` bullets:
  - the imported local worktree contains h-BN-specific workflow code and case runs
  - the existing baseline candidate already exposes a comparison CSV and a metric contract
  - the remaining trust gap is command-path verification, not baseline discovery
- what the baseline actually does:
  - compares a baseline h-BN smoke case against a closed-loop XPFC-enabled variant on the `sw_like_single` defect family
- what still needs verification:
  - the direct LAMMPS minimization smoke on the remote server
  - a concise verification note and updated gate decision

## 5. Optional Code Touchpoints

| Path | Role | Why it matters now | Expected action | Notes |
|---|---|---|---|---|
| `/Users/bojingkai/Desktop/20250612-2/revision_support/hbn_06_case_runs/true_hbn_sw_like_single_smoke_local_20260406/sw_like_single/hbn_extep_minimize.in` | source minimize input | direct h-BN smoke entrypoint | inspect / copy | renamed to `minimize.in` inside quest-local verification package |
| `/Users/bojingkai/Desktop/20250612-2/revision_support/hbn_06_case_runs/true_hbn_sw_like_single_smoke_local_20260406/sw_like_single/BN.extep` | ExTeP parameter file | required by `pair_coeff` | inspect / copy | staged without modification |
| `/Users/bojingkai/Desktop/20250612-2/revision_support/hbn_06_case_runs/true_hbn_sw_like_single_smoke_local_20260406/sw_like_single/hbn_with_defects_and_edges.data` | h-BN structure data | required by `read_data` | inspect / copy | staged without modification |
| `/Users/bojingkai/Desktop/Oxford/DeepScientist/quests/002/baselines/imported/hbn-local-poc-20260406/json/metric_contract.json` | accepted comparison surface | keeps downstream metrics stable | inspect / leave alone for now | revise only if verification-state wording changes after the smoke |

## 6. Optional Verification Plan

- required result files:
  - `hbn_extep_minimize.log`
  - `hbn_monolayer_minimized.data`
  - `remote_smoke.stdout.log`
- required metric keys:
  - keep the canonical imported keys unchanged
  - this smoke adds command-path evidence rather than a new metric surface
- comparability checks:
  - same `sw_like_single` case identity as the imported baseline contract
  - same `BN.extep` and h-BN structure inputs as the imported smoke case
- acceptance condition:
  - direct remote smoke succeeds and produces the expected files
  - verification note explains why the imported baseline can now be treated as verified or still caveated
- downgrade / blocked condition:
  - remote smoke fails after one corrected retry, or the output file set is incomplete

## 7. Checklist Link

- checklist path:
  - `CHECKLIST.md`
- which item should move next:
  - `smoke decision is explicit`

## 8. Revision Log

| Time | What changed | Why it changed | Impact on execution |
|---|---|---|---|
| 2026-04-06 | Replaced the old local Python slow-start smoke route with a remote direct LAMMPS smoke route | The user supplied a verified remote server and MPI command; the direct `hbn_extep_minimize.in` path is the narrowest trustworthy validation target | Baseline verification can proceed without waiting on the slower Python workflow import path |
