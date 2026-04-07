# First full remote scientific repaired pilot on the one-event non-vacancy SW_BN_like contract

- Run id: `pilot-hbn-extep-repaired-main-002`
- Branch: `run/pilot-hbn-extep-repaired-main-002`
- Parent branch: `idea/002-idea-0c4a58f8`
- Worktree: `/Users/bojingkai/Desktop/Oxford/DeepScientist/quests/002/.ds/worktrees/pilot-hbn-extep-repaired-main-002`
- Idea: `none`
- Baseline: `hbn-local-poc-20260406`
- Baseline variant: `sw_bn_like_single`
- Dataset scope: `accepted one-event h-bn comparison surface: true_hbn_supercell_builder, 30x30 cell, baseline variant sw_bn_like_single, target event_actual_total=1`
- Verdict: `mixed_valid_pilot`
- Status: `completed`

## Hypothesis

The smoke-validated non-vacancy repaired-pilot contract would stay fully comparable to the accepted one-event h-BN baseline surface and repair the main failure mode of the categorical V_B line by realizing a one-event SW_BN_like defect while recovering a stronger mechanical profile.

## Setup

Dedicated run workspace: run/pilot-hbn-extep-repaired-main-002. Geometry source: true_hbn_supercell_builder with 30x30 h-BN cell. Contract: scientific_repaired_pilot with rho_evt=1/1799, beta_b=0.5, p_vbn=0, p_as=0.25, p_sw_like=0.3, and explicit single_vacancy_mode=paired_center_gauge on the unchanged one-event comparison surface. Remote execution path used the repaired remote wrapper with 64 MPI ranks and 2 OMP threads.

## Execution

1. Prepared the dedicated run workspace from idea/002-idea-0c4a58f8. 2. Re-ran `python experiments/main/pilot-hbn-extep-repaired-001/scripts/run_hbn_repaired_remote.py --mode prepare --prepare-profile main` successfully in the run workspace. 3. Launched `python experiments/main/pilot-hbn-extep-repaired-001/scripts/run_hbn_repaired_remote.py --mode main` as managed bash session bash-7d147ad2. 4. The remote wrapper completed successfully with exit code 0 and exported its shell log to outputs/remote_main/bash.log.

## Results

The main run completed successfully with workflow_success=true and workflow_status state backend_completed. The realized defect package stayed on the intended surface: event_actual_total=1 with SW_BN_like=1 and no vacancy or antisite events. Headline metrics were youngs_modulus_gpa=734.4140203001876, fracture_strength_gpa=15.557662, toughness_gj_m3=0.16539694775, formation_energy_proxy_ev=8.09388200039757, and formation_energy_per_event_ev=8.09388200039757. Species-integrity metrics stayed aligned with the accepted baseline surface: input_atoms=3598, input_b=1799, input_n=1799, minimized_atoms=3598, minimized_b=1799, minimized_n=1799, is_valid=1.

## Conclusion

The first full non-vacancy repaired pilot succeeded cleanly, stayed comparable, and materially improved on the failed categorical V_B line. The active ExTeP line has recovered to a mixed but credible state, with modulus clearly above baseline and formation energy back to baseline-level parity, but fracture strength remains the headline remaining weakness.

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
- `artifacts/_index.jsonl`
- `experiments/main/pilot-hbn-extep-repaired-001/outputs/remote_main/driver_summary.json`
- `experiments/main/pilot-hbn-extep-repaired-001/outputs/remote_main/repaired_pilot_main/backend_summary.json`
- `experiments/main/pilot-hbn-extep-repaired-001/outputs/remote_main/repaired_pilot_main/config.normalized.json`
- `experiments/main/pilot-hbn-extep-repaired-001/outputs/remote_main/repaired_pilot_main/hbn_defect_centers.txt`
- `experiments/main/pilot-hbn-extep-repaired-001/outputs/remote_main/repaired_pilot_main/hbn_extep_minimize.log`
- `experiments/main/pilot-hbn-extep-repaired-001/outputs/remote_main/repaired_pilot_main/hbn_extep_stretched.data`
- `experiments/main/pilot-hbn-extep-repaired-001/outputs/remote_main/repaired_pilot_main/hbn_extep_tensile.lammpstrj`
- `experiments/main/pilot-hbn-extep-repaired-001/outputs/remote_main/repaired_pilot_main/hbn_extep_tensile_main.log`
- `experiments/main/pilot-hbn-extep-repaired-001/outputs/remote_main/repaired_pilot_main/hbn_extep_tensile_stress_strain.log`
- `experiments/main/pilot-hbn-extep-repaired-001/outputs/remote_main/repaired_pilot_main/hbn_monolayer_minimized.data`
- `experiments/main/pilot-hbn-extep-repaired-001/outputs/remote_main/repaired_pilot_main/hbn_with_defects_and_edges.data`
- `experiments/main/pilot-hbn-extep-repaired-001/outputs/remote_main/repaired_pilot_main/remote_run.stdout.log`
- `experiments/main/pilot-hbn-extep-repaired-001/outputs/remote_main/repaired_pilot_main/workflow_objectives.json`
- `experiments/main/pilot-hbn-extep-repaired-001/outputs/remote_main/repaired_pilot_main/workflow_status.json`
- `artifacts/decisions/decision-a79b23ff.json`
- `artifacts/decisions/decision-e548a5c2.json`
- `artifacts/progress/progress-3c175a35.json`

## Evidence Paths

- `experiments/main/pilot-hbn-extep-repaired-001/outputs/remote_main/driver_summary.json`
- `experiments/main/pilot-hbn-extep-repaired-001/outputs/remote_main/repaired_pilot_main/workflow_status.json`
- `experiments/main/pilot-hbn-extep-repaired-001/outputs/remote_main/repaired_pilot_main/backend_summary.json`
- `experiments/main/pilot-hbn-extep-repaired-001/outputs/remote_main/repaired_pilot_main/hbn_defect_centers.txt`
- `experiments/main/pilot-hbn-extep-repaired-001/outputs/remote_main/bash.log`

## Config Paths

- `experiments/main/pilot-hbn-extep-repaired-001/scripts/repaired_pilot_contract.py`
- `experiments/main/pilot-hbn-extep-repaired-001/scripts/run_hbn_repaired_remote.py`
- `experiments/main/pilot-hbn-extep-repaired-001/outputs/remote_main/repaired_pilot_main/config.normalized.json`

## Notes

- Compared with baseline, youngs_modulus_gpa improved by +5.5253 and toughness_gj_m3 improved by +0.000123, while fracture_strength_gpa fell by -0.7190 and formation_energy_proxy_ev was effectively flat but microscopically worse by +0.000008 on a minimize metric.
- Compared with the failed categorical V_B line, youngs_modulus_gpa improved by about +5.6026, toughness_gj_m3 improved by about +0.00380, formation_energy_proxy_ev improved by about -2.8507, and fracture_strength_gpa was only slightly worse by about -0.0321.
- Caveat: backend_summary still describes the current SW_BN_like geometric seed as a proof-of-concept implementation rather than a calibrated h-BN defect model, so this run strengthens the direction without closing the paper-facing claim by itself.

## Evaluation Summary

- Takeaway: The first full non-vacancy repaired pilot completed cleanly and comparably. It materially improves on the failed categorical V_B line, but versus the accepted baseline it remains mixed because fracture strength is still lower even though modulus is clearly higher and toughness is slightly higher.
- Claim Update: strengthens_but_still_mixed
- Baseline Relation: mixed
- Comparability: high
- Failure Mode: headline_metric_gap
- Next Action: decision

## Delivery Policy

- Research paper required: `True`
- Recommended next route: `analysis_or_write`
- Reason: Research paper mode is enabled. The run looks promising, so the next route should usually strengthen the evidence and move toward analysis or writing rather than stopping at the algorithm result alone.
