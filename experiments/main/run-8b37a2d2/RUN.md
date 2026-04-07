# Calibration-path validation rerun for SW_BN_like on the unchanged one-event h-BN surface

- Run id: `run-8b37a2d2`
- Branch: `run/run-8b37a2d2`
- Parent branch: `idea/002-idea-4f0e4927`
- Worktree: `/Users/bojingkai/Desktop/Oxford/DeepScientist/quests/002/.ds/worktrees/idea-idea-4f0e4927`
- Idea: `idea-4f0e4927`
- Baseline: `hbn-local-poc-20260406`
- Baseline variant: `sw_bn_like_single`
- Dataset scope: `accepted one-event typed h-bn baseline surface (`sw_bn_like_single`) only.`
- Verdict: `valid_but_no_new_signal`
- Status: `completed`

## Hypothesis

If the SW_BN_like calibration line had already changed the effective experiment object, then the new calibrated pilot on the unchanged one-event surface should change at least one headline metric or otherwise provide new evidence about the fracture-strength gap relative to pilot-hbn-extep-repaired-main-002.

## Setup

Run branch run/pilot-hbn-extep-swbnlike-calibrated-main-001 from idea-4f0e4927. Remote LAMMPS execution used the repaired-pilot path with 64 MPI ranks and 2 OMP threads on nanolab2023, preserving the accepted sw_bn_like_single typed h-BN comparison surface and center-gauged one-event site policy.

## Execution

Executed `python experiments/main/pilot-hbn-extep-repaired-001/scripts/run_hbn_repaired_remote.py --mode main` in the dedicated run worktree. The command started at 2026-04-07T00:55:01+00:00 and finished at 2026-04-07T00:55:53+00:00 with exit_code=0. Output root: swbnlike_calibrated_main. workflow_success=true; minimize_returncode=0; tensile_returncode=0; remote host=nanolab2023; remote path=/home/rc/deepscientist/quest002/pilot-hbn-extep-repaired-001/swbnlike_calibrated_main.

## Results

workflow_success=true; backend_completed; event_target_total=1; event_actual_total=1; SW_BN_like=1; V_B=0; V_N=0; AS_pair=0; input_atoms=3598; input_b=1799; input_n=1799; minimized_atoms=3598; minimized_b=1799; minimized_n=1799; youngs_modulus_gpa=734.4140203001876; fracture_strength_gpa=15.557662; toughness_gj_m3=0.16539694775; formation_energy_proxy_ev=8.09388200039757; formation_energy_per_event_ev=8.09388200039757.

## Conclusion

The calibrated run is trustworthy as an execution-path validation, but it does not yet validate the intended geometry/placement calibration claim because the realized metrics are unchanged from pilot-hbn-extep-repaired-main-002 and the branch diff did not yet modify the backend realization files where that calibration should live.

## Metrics Summary

- `youngs_modulus_gpa` = 734.414
- `fracture_strength_gpa` = 15.5577
- `toughness_gj_m3` = 0.1654
- `formation_energy_proxy_ev` = 8.0939
- `formation_energy_per_event_ev` = 8.0939
- `event_actual_total` = 1
- `input_atoms` = 3598
- `input_b` = 1799
- `input_n` = 1799
- `minimized_atoms` = 3598
- `minimized_b` = 1799
- `minimized_n` = 1799
- `is_valid` = 1

## Baseline Comparison

- `youngs_modulus_gpa`: run=734.414 baseline=728.8887 delta=5.5253 (better)
- `fracture_strength_gpa`: run=15.5577 baseline=16.2767 delta=-0.719 (worse)
- `toughness_gj_m3`: run=0.1654 baseline=0.1653 delta=0.0001 (better)
- `formation_energy_proxy_ev`: run=8.0939 baseline=8.0939 delta=0 (worse)
- `formation_energy_per_event_ev`: run=8.0939 baseline=8.0939 delta=0 (worse)
- `event_actual_total`: run=1 baseline=1 delta=0 (worse)
- `input_atoms`: run=3598 baseline=3598 delta=0 (worse)
- `input_b`: run=1799 baseline=1799 delta=0 (worse)
- `input_n`: run=1799 baseline=1799 delta=0 (worse)
- `minimized_atoms`: run=3598 baseline=3598 delta=0 (worse)
- `minimized_b`: run=1799 baseline=1799 delta=0 (worse)
- `minimized_n`: run=1799 baseline=1799 delta=0 (worse)
- `is_valid`: run=1 baseline=1 delta=0 (worse)

## Changed Files

- `.DS_Store`
- `.ds/codex-home/models_cache.json`
- `.ds/codex-home/sessions/2026/04/07/rollout-2026-04-07T09-56-41-019d6571-105f-7e31-a633-d14893a392f4.jsonl`
- `.ds/codex-home/state_5.sqlite-wal`

## Evidence Paths

- `/Users/bojingkai/Desktop/Oxford/DeepScientist/quests/002/.ds/worktrees/run-8b37a2d2/experiments/main/pilot-hbn-extep-repaired-001/outputs/swbnlike_calibrated_main/driver_summary.json`
- `/Users/bojingkai/Desktop/Oxford/DeepScientist/quests/002/.ds/worktrees/run-8b37a2d2/experiments/main/pilot-hbn-extep-repaired-001/outputs/swbnlike_calibrated_main/swbnlike_calibrated_main/backend_summary.json`
- `/Users/bojingkai/Desktop/Oxford/DeepScientist/quests/002/.ds/worktrees/run-8b37a2d2/experiments/main/pilot-hbn-extep-repaired-001/outputs/swbnlike_calibrated_main/swbnlike_calibrated_main/workflow_status.json`

## Evaluation Summary

- Takeaway: The run completed successfully and remained fully comparable to the accepted baseline surface, but it did not produce new scientific movement beyond the previous mixed-valid non-vacancy run.
- Claim Update: neutral_to_weakened
- Baseline Relation: mixed_but_unchanged_vs_prior_nonvacancy_run
- Comparability: high
- Failure Mode: implementation_gap
- Next Action: revise_implementation_before_next_run

## Delivery Policy

- Research paper required: `True`
- Recommended next route: `analysis_or_write`
- Reason: Research paper mode is enabled. The run looks promising, so the next route should usually strengthen the evidence and move toward analysis or writing rather than stopping at the algorithm result alone.
