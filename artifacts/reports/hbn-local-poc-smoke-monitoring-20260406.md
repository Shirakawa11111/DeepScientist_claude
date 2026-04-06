# h-BN Local PoC Smoke Monitoring Note

## Scope

- baseline candidate: `hbn-local-poc-20260406`
- variant: `sw_bn_like_single`
- source: external local worktree `/Users/bojingkai/Desktop/20250612-2`
- monitoring date: 2026-04-06

## Confirmed Evidence

- existing external smoke artifact reports:
  - `workflow_success = true`
  - `youngs_modulus = 728.8887494071296`
  - `fracture_strength = 16.276708`
  - `toughness = 0.165273999945`
- existing external closed-loop artifact reports:
  - `state = completed`
  - `youngs_modulus_gpa_closed_loop = 706.0754364727956`
  - `fracture_strength_gpa_closed_loop = 14.696723`
  - `toughness_gj_m3_closed_loop = 0.162833812535`
  - `is_valid_closed_loop = true`
- quest-local mirrors now exist under:
  - `baselines/imported/hbn-local-poc-20260406/source_snapshot/`

## Fresh Verification Status

- first fresh smoke launch:
  - terminated manually after more than 4 minutes with no visible log lines and no new source-side output files
  - at that time there was no visible `lmp_mpi` child process
- second fresh smoke launch with headless matplotlib settings:
  - showed the same silent startup pattern
  - was also stopped before natural completion
- follow-up import-time diagnostic:
  - proved the process was still progressing through a very heavy scientific import chain rather than hard deadlocking
  - the slowest observed imports were in `pandas`, then `matplotlib` / `PIL`, then `scipy`

## Revised Judgment

- the earlier “stalled” interpretation was too strong
- current best judgment:
  - the fresh smoke rerun is `slow_start_under_monitoring`
  - the candidate baseline is still `usable_with_verification`
  - the baseline gate remains unresolved

## Recommended Next Step

- continue monitoring the current import-time smoke run until one of these happens:
  - it exits import and reaches the real h-BN workflow
  - it produces refreshed smoke-side output files
  - it fails explicitly with an error that justifies a repair path

## What Should Not Be Repeated

- do not keep launching identical fresh smoke runs after only 1-4 minutes of silence
- do not confirm the baseline gate from chat memory alone
