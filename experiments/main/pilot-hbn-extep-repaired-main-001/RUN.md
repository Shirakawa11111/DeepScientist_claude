# First full remote scientific repaired pilot on the center-gauged categorical one-event V_B contract

- Run id: `pilot-hbn-extep-repaired-main-001`
- Branch: `run/pilot-hbn-extep-repaired-main-001`
- Parent branch: `idea/002-idea-675c4b98`
- Worktree: `/Users/bojingkai/Desktop/Oxford/DeepScientist/quests/002/.ds/worktrees/pilot-hbn-extep-repaired-main-001`
- Idea: `none`
- Baseline: `hbn-local-poc-20260406`
- Baseline variant: `sw_bn_like_single`
- Dataset scope: `accepted one-event h-bn comparison surface: true_hbn_supercell_builder, 30x30 cell, baseline variant sw_bn_like_single, event_actual_total=1.`
- Verdict: `valid_worse_than_baseline`
- Status: `completed`

## Hypothesis

The validated center-gauged categorical one-event V_B repaired-pilot contract will remain fully comparable to the accepted baseline surface and yield a cleaner, potentially competitive mechanical comparison than the earlier mixed-valid ExTeP pilot.

## Setup

Active line: idea-675c4b98. Dedicated run workspace: run/pilot-hbn-extep-repaired-main-001. Geometry source: true_hbn_supercell_builder with 30x30 h-BN cell. Contract: scientific_repaired_pilot with rho_evt=1/1799, beta_b=0.95, p_vbn=0, p_as=0, p_sw_like=0, and explicit single_vacancy_mode=paired_center_gauge on the unchanged one-event comparison surface. Remote execution path used the repaired remote wrapper with 64 MPI ranks and 2 OMP threads.

## Execution

1. Added a distinct remote main/full mode to the repaired remote runner so full runs write to outputs/remote_main/repaired_pilot_main instead of reusing smoke artifacts. 2. Ran `--mode prepare --prepare-profile main` successfully in the dedicated run workspace. 3. Launched `python experiments/main/pilot-hbn-extep-repaired-001/scripts/run_hbn_repaired_remote.py --mode main` via managed bash session bash-40119b80. 4. The remote wrapper completed successfully and mirrored durable outputs back into the run workspace.

## Results

The first full repaired pilot completed successfully with workflow_success=true and backend_completed state. The realized defect package stayed on the intended narrowed surface: event_actual_total=1 with a single V_B event and paired_center_gauge single-vacancy policy. Headline metrics were: youngs_modulus_gpa=728.8114184146341, fracture_strength_gpa=15.589735, toughness_gj_m3=0.1616016708375, formation_energy_proxy_ev=10.944594768476232, formation_energy_per_event_ev=10.944594768476232. Derived integrity metrics were: input_atoms=3597, input_b=1798, input_n=1799, minimized_atoms=3597, minimized_b=1798, minimized_n=1799, is_valid=1.

## Conclusion

This main run strengthens the execution and comparability story for the narrowed center-gauged categorical V_B line, but it weakens any improvement claim against the accepted SW_BN_like single-defect baseline. Young's modulus is essentially flat versus baseline, while fracture strength, toughness, and formation-energy proxies are worse. The correct next move is not another broad launch from the same premise, but an explicit post-result decision on whether to branch, downgrade the claim, or run tightly targeted follow-up analysis.

## Metrics Summary

- `youngs_modulus_gpa` = 728.8114
- `fracture_strength_gpa` = 15.5897
- `toughness_gj_m3` = 0.1616
- `formation_energy_proxy_ev` = 10.9446
- `formation_energy_per_event_ev` = 10.9446
- `event_actual_total` = 1
- `input_atoms` = 3597
- `input_b` = 1798
- `input_n` = 1799
- `minimized_atoms` = 3597
- `minimized_b` = 1798
- `minimized_n` = 1799
- `is_valid` = 1

## Baseline Comparison

- `youngs_modulus_gpa`: run=728.8114 baseline=728.8887 delta=-0.0773 (worse)
- `fracture_strength_gpa`: run=15.5897 baseline=16.2767 delta=-0.687 (worse)
- `toughness_gj_m3`: run=0.1616 baseline=0.1653 delta=-0.0037 (worse)
- `formation_energy_proxy_ev`: run=10.9446 baseline=8.0939 delta=2.8507 (worse)
- `formation_energy_per_event_ev`: run=10.9446 baseline=8.0939 delta=2.8507 (worse)
- `event_actual_total`: run=1 baseline=1 delta=0 (worse)
- `input_atoms`: run=3597 baseline=3598 delta=-1 (worse)
- `input_b`: run=1798 baseline=1799 delta=-1 (worse)
- `input_n`: run=1799 baseline=1799 delta=0 (worse)
- `minimized_atoms`: run=3597 baseline=3598 delta=-1 (worse)
- `minimized_b`: run=1798 baseline=1799 delta=-1 (worse)
- `minimized_n`: run=1799 baseline=1799 delta=0 (worse)
- `is_valid`: run=1 baseline=1 delta=0 (worse)

## Changed Files

- `experiments/main/pilot-hbn-extep-repaired-001/scripts/run_hbn_repaired_remote.py`

## Evidence Paths

- `/Users/bojingkai/Desktop/Oxford/DeepScientist/quests/002/.ds/worktrees/pilot-hbn-extep-repaired-main-001/experiments/main/pilot-hbn-extep-repaired-001/outputs/remote_main/driver_summary.json`
- `/Users/bojingkai/Desktop/Oxford/DeepScientist/quests/002/.ds/worktrees/pilot-hbn-extep-repaired-main-001/experiments/main/pilot-hbn-extep-repaired-001/outputs/remote_main/repaired_pilot_main/workflow_status.json`
- `/Users/bojingkai/Desktop/Oxford/DeepScientist/quests/002/.ds/worktrees/pilot-hbn-extep-repaired-main-001/experiments/main/pilot-hbn-extep-repaired-001/outputs/remote_main/repaired_pilot_main/backend_summary.json`
- `/Users/bojingkai/Desktop/Oxford/DeepScientist/quests/002/.ds/worktrees/pilot-hbn-extep-repaired-main-001/experiments/main/pilot-hbn-extep-repaired-001/outputs/remote_main/repaired_pilot_main/hbn_defect_centers.txt`
- `/Users/bojingkai/Desktop/Oxford/DeepScientist/quests/002/.ds/bash_exec/bash-40119b80/terminal.log`

## Config Paths

- `experiments/main/pilot-hbn-extep-repaired-001/scripts/repaired_pilot_contract.py`
- `experiments/main/pilot-hbn-extep-repaired-001/scripts/run_hbn_repaired_remote.py`
- `experiments/main/pilot-hbn-extep-repaired-001/outputs/remote_main/repaired_pilot_main/config.normalized.json`

## Notes

- Input/minimized species counts were derived from the accepted 30x30 h-BN single-event surface (1799 B + 1799 N before defect insertion) plus the realized V_B defect count reported in backend_summary.json.
- The minimized atom count matched the input defected structure atom count (3597), so minimized_b/minimized_n were kept equal to the derived input species counts.

## Evaluation Summary

- Takeaway: The first full center-gauged categorical V_B repaired pilot completed cleanly and comparably, but it is worse than the accepted baseline on fracture strength, toughness, and formation-energy proxies while Young's modulus stays essentially flat.
- Claim Update: weakens
- Baseline Relation: worse
- Comparability: high
- Failure Mode: direction
- Next Action: revise_idea

## Delivery Policy

- Research paper required: `True`
- Recommended next route: `revise_idea`
- Reason: Research paper mode is enabled, but the current run does not beat the baseline clearly enough. Revise the direction or strengthen the method before writing.
