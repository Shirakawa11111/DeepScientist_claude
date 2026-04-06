# Verification

## Baseline

- baseline id: `hbn-local-poc-20260406`
- variant id: `sw_bn_like_single`
- route: `import + remote smoke verification`
- verification date: `2026-04-06`

## Evidence Used

- imported metric contract:
  - `baselines/imported/hbn-local-poc-20260406/json/metric_contract.json`
- imported baseline snapshots:
  - `source_snapshot/smoke_result.json`
  - `source_snapshot/run_status.json`
  - `source_snapshot/baseline_vs_closed_loop_comparison.csv`
- new remote smoke outputs:
  - `../../local/hbn-local-poc-20260406-remote-smoke/outputs/hbn_extep_minimize.log`
  - `../../local/hbn-local-poc-20260406-remote-smoke/outputs/hbn_monolayer_minimized.data`
  - `../../local/hbn-local-poc-20260406-remote-smoke/outputs/remote_smoke.stdout.log`
  - `../../local/hbn-local-poc-20260406-remote-smoke/outputs/remote_run_meta.txt`

## Verification Result

- status: `passed_with_scope_note`
- remote host: `nanolab2023`
- remote command shape:
  - `module load mpi/openmpi-x86_64`
  - `OMP_NUM_THREADS=2 mpirun -np 64 lmp_openmpi -in minimize.in -pk omp 2 -sf omp`
- key observations:
  - direct remote LAMMPS smoke exited with code `0`
  - `hbn_extep_minimize.log` and `hbn_monolayer_minimized.data` were produced and mirrored back into the quest
  - the minimization ran `248` iterations and reduced the total energy from `-23612.7282316647` to `-23656.1461290783`
  - the staged input and minimized output both report `3598 atoms` and `2 atom types`
  - no `read_data`, `pair_coeff`, or minimization failure appeared in the mirrored logs

## Trust Judgment

This imported baseline candidate is now trustworthy enough to open the baseline gate for downstream idea selection and comparison work.

The acceptance scope is explicit:

- the canonical comparison surface still comes from the imported snapshot and metric contract
- the new remote smoke validates the direct h-BN ExTeP minimization command path on the user-provided MPI server
- this verification does not fully reproduce the higher-level Python workflow or tensile post-processing path, so those layers remain reuse-with-audit evidence rather than freshly rerun evidence

That scope is acceptable for the current baseline gate because the main unresolved trust gap was the direct LAMMPS command path, and that gap is now closed with durable evidence.

## Next Anchor

- recommended next stage: `idea`
- next task:
  - start the literature-grounded route-selection pass on top of this accepted imported baseline
