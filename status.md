# Status

Baseline verification completed.

- Accepted baseline: `hbn-local-poc-20260406` (`sw_bn_like_single`)
- Verification route: imported baseline candidate plus direct remote LAMMPS smoke on `nanolab2023`
- Key evidence:
  - remote `64` MPI x `2` OMP smoke passed
  - mirrored minimized data file was produced
  - input and output both reported `3598` atoms
- Current recommendation:
  - move to `idea` for literature-grounded route selection relative to the accepted baseline
