# Planned first full remote scientific repaired pilot on the one-event non-vacancy SW_BN_like contract

- Run id: `pilot-hbn-extep-repaired-main-002`
- Branch: `pending dedicated run branch from idea/002-idea-0c4a58f8`
- Parent branch: `idea/002-idea-0c4a58f8`
- Prep worktree: `/Users/bojingkai/Desktop/Oxford/DeepScientist/quests/002/.ds/worktrees/idea-idea-0c4a58f8`
- Idea: `idea-0c4a58f8`
- Baseline: `hbn-local-poc-20260406`
- Baseline variant: `sw_bn_like_single`
- Dataset scope: `accepted one-event h-BN comparison surface: true_hbn_supercell_builder, 30x30 cell, baseline variant sw_bn_like_single, target event_actual_total=1.`
- Verdict: `pending`
- Status: `planned`

## Hypothesis

The smoke-validated non-vacancy repaired-pilot contract will stay comparable to the accepted one-event baseline surface and yield a stronger mechanical profile than the failed categorical `V_B` child line while preserving explicit one-event defect identity.

## Setup

Active line: `idea-0c4a58f8`. Geometry source: `true_hbn_supercell_builder` with 30x30 h-BN cell. Contract: `scientific_repaired_pilot` with `rho_evt=1/1799`, `beta_b=0.5`, `p_vbn=0`, `p_as=0.25`, `p_sw_like=0.3`, and explicit `single_vacancy_mode=paired_center_gauge` on the unchanged one-event comparison surface. Remote execution path uses the repaired remote wrapper with 64 MPI ranks and 2 OMP threads.

## Pre-Launch Evidence

1. Local smoke already completed successfully and realized the intended one-event identity: `event_actual_total = 1`, `SW_BN_like = 1`, `V_B = 0`, `V_N = 0`.
2. Main-profile prepare already completed successfully and wrote `outputs/remote_main/driver_summary.json` with:
   - `profile = main`
   - `wrapper_exists = true`
   - `source_root_exists = true`
   - `case_dir = outputs/remote_main/repaired_pilot_main`
3. The current launcher already supports dedicated main output routing through `python experiments/main/pilot-hbn-extep-repaired-001/scripts/run_hbn_repaired_remote.py --mode main`.

## Launch Plan

1. Materialize a dedicated child run branch for `pilot-hbn-extep-repaired-main-002`.
2. Re-run `--mode prepare --prepare-profile main` in that run workspace if the branch switch changed paths or outputs.
3. Launch:
   `python experiments/main/pilot-hbn-extep-repaired-001/scripts/run_hbn_repaired_remote.py --mode main`
4. Keep all outputs under `experiments/main/pilot-hbn-extep-repaired-001/outputs/remote_main/repaired_pilot_main/`.

## Monitoring Plan

1. Monitor the managed `bash_exec` session rather than re-running the launcher blindly.
2. First checks: about `60s`, `120s`, then `300s` if the run is still active and progressing.
3. Primary health signals:
   - session still running or exits cleanly
   - `outputs/remote_main/driver_summary.json` remains readable
   - `outputs/remote_main/repaired_pilot_main/workflow_status.json` appears
   - `outputs/remote_main/repaired_pilot_main/backend_summary.json` appears
4. Comparability signals to confirm before accepting the run:
   - required workflow objectives exist
   - realized `event_actual_total = 1`
   - realized defect identity does not collapse back to vacancy-dominant counts

## Fallback And Stop Conditions

- If the managed session exits before durable workflow outputs appear, stop and capture the shell log before any retry.
- If the realized defect counts revert to vacancy-dominant identity on the accepted one-event surface, downgrade the line and record the failure instead of retrying blindly.
- If required metrics or species-integrity outputs are missing, treat the run as invalid rather than partially successful.
- If the remote wrapper path or module environment fails, record the exact failure and retry only after the launcher path is corrected.

## Expected Outputs

- `experiments/main/pilot-hbn-extep-repaired-001/outputs/remote_main/driver_summary.json`
- `experiments/main/pilot-hbn-extep-repaired-001/outputs/remote_main/repaired_pilot_main/workflow_status.json`
- `experiments/main/pilot-hbn-extep-repaired-001/outputs/remote_main/repaired_pilot_main/backend_summary.json`
- `experiments/main/pilot-hbn-extep-repaired-001/outputs/remote_main/repaired_pilot_main/config.normalized.json`
- managed `bash_exec` terminal log for the main launch

## Evidence Paths

- `/Users/bojingkai/Desktop/Oxford/DeepScientist/quests/002/.ds/worktrees/idea-idea-0c4a58f8/experiments/main/pilot-hbn-extep-repaired-001/outputs/local_smoke/smoke_result.json`
- `/Users/bojingkai/Desktop/Oxford/DeepScientist/quests/002/.ds/worktrees/idea-idea-0c4a58f8/experiments/main/pilot-hbn-extep-repaired-001/outputs/remote_main/driver_summary.json`
- `/Users/bojingkai/Desktop/Oxford/DeepScientist/quests/002/.ds/worktrees/idea-idea-0c4a58f8/experiments/main/pilot-hbn-extep-repaired-001/scripts/repaired_pilot_contract.py`
- `/Users/bojingkai/Desktop/Oxford/DeepScientist/quests/002/.ds/worktrees/idea-idea-0c4a58f8/experiments/main/pilot-hbn-extep-repaired-001/scripts/run_hbn_repaired_remote.py`

## Notes

- This file is the launch-facing control note for the planned main run, not the post-run result report.
- After the run finishes, update this file or replace it with the completed run record on the dedicated `run/*` branch.
