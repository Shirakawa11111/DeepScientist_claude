# Summary

Completed milestone: the h-BN baseline gate has been cleared through a direct remote LAMMPS smoke verification.

- Accepted baseline:
  - `hbn-local-poc-20260406` variant `sw_bn_like_single`
- What changed:
  - created a quest-local remote smoke package and runner under `baselines/local/hbn-local-poc-20260406-remote-smoke/`
  - ran the smoke on `nanolab2023` with `64` MPI ranks and `2` OpenMP threads
  - mirrored the resulting logs and minimized data back into the quest
- Why it matters:
  - the imported h-BN baseline no longer depends on the earlier slow local Python smoke path for trust
  - downstream idea selection can now use a durable accepted comparator
- Main caveat:
  - the higher-level Python workflow and tensile post-processing remain reuse-with-audit evidence rather than freshly rerun evidence
