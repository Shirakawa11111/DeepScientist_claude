# CHECKLIST

## Identity

- baseline id: `hbn-local-poc-20260406`
- route: `import + remote smoke verification`
- owner stage: `baseline`

## Core

- [x] baseline object and route are explicit
- [x] dataset / split and metric contract are explicit enough to judge comparability
- [x] `PLAN.md` captures the command path, expected outputs, acceptance condition, and fallback
- [x] smoke decision is explicit:
  - remote direct LAMMPS smoke is the active verification route
  - use the staged `sw_like_single` h-BN ExTeP case and the user-provided `64` MPI x `2` OMP command shape
- [x] real validation/run decision is explicit:
  - this remote smoke is the current real validation step because it directly exercises the LAMMPS minimization path that the imported baseline depends on
- [x] expected result files and required metrics are checked
- [x] baseline is accepted, blocked, or waived with a durable note

## Closeout

- [x] concise `1-2` sentence baseline summary written
- [x] next stage named explicitly

## Optional Expansion

- [ ] paper source identified
- [x] repo source identified
- [ ] paper read enough to restate the core method faithfully
- [x] repo read enough to identify the real entrypoints
- [x] main files to inspect or modify listed
- [x] working directory confirmed
- [x] environment route chosen
- [x] key dependencies checked
- [x] model / data download path confirmed
- [ ] fallback source recorded for critical downloads
- [x] monitoring cadence started
- [x] health signals confirmed
- [x] any execution deviation reflected back into `PLAN.md`
- [x] verification note written
