# Quest-local remote SW-like single smoke for the ExTeP h-BN mainline

- Run id: `pilot-hbn-extep-defectspace-001`
- Branch: `run/pilot-hbn-extep-defectspace-001`
- Parent branch: `idea/002-idea-9b37276b`
- Worktree: `/Users/bojingkai/Desktop/Oxford/DeepScientist/quests/002/.ds/worktrees/pilot-hbn-extep-defectspace-001`
- Idea: `idea-9b37276b`
- Baseline: `hbn-local-poc-20260406`
- Baseline variant: `sw_bn_like_single`
- Dataset scope: `accepted typed h-bn sw_like_single comparison surface only.`
- Verdict: `mixed_valid_pilot`
- Status: `completed`

## Hypothesis

A quest-local minimal source mirror plus a remote LAMMPS wrapper can execute a valid baseline-comparable SW-like single h-BN ExTeP smoke on the selected mainline.

## Setup

Imported the minimum quest-local h-BN source subtree into run/pilot-hbn-extep-defectspace-001, created a quest-local pilot runner and remote ssh-based LAMMPS wrapper, and executed the sw_like_single case with one SW-like event on the user-provided remote server path.

## Execution

The run executed through experiments/main/pilot-hbn-extep-defectspace-001/scripts/run_hbn_sw_like_single_remote.py in smoke mode. The remote wrapper uploaded the generated case to nanolab2023, loaded mpi/openmpi-x86_64, and ran LAMMPS with 64 MPI ranks and 2 OpenMP threads using hbn_extep_tensile.in. Both minimize and tensile stages returned code 0.

## Results

workflow_success=true; event_target_total=1 and event_actual_total=1; SW_BN_like=1; minimize_returncode=0; tensile_returncode=0; remote host=nanolab2023; remote path=/home/rc/deepscientist/quest002/pilot-hbn-extep-defectspace-001/sw_like_single.

## Conclusion

The remote path and baseline comparability are now trusted for this run line, but the scientific signal is still only pilot-grade because the metric deltas are mixed and the SW_BN_like semantics remain proof-of-concept.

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

- `src/multiscale_modules/`
- `src/testing/`
- `src/rw_lab/`
- `src/utils/`
- `src/lammps_scripts/`
- `src/optimization/hbn_defect_space.py`
- `experiments/main/pilot-hbn-extep-defectspace-001/scripts/run_hbn_sw_like_single_remote.py`
- `experiments/main/pilot-hbn-extep-defectspace-001/scripts/remote_lammps_wrapper.sh`
- `experiments/main/pilot-hbn-extep-defectspace-001/source_import_manifest.md`
- `plan.md`
- `CHECKLIST.md`
- `status.md`

## Evidence Paths

- `experiments/main/pilot-hbn-extep-defectspace-001/outputs/remote_smoke/sw_like_single/backend_summary.json`
- `experiments/main/pilot-hbn-extep-defectspace-001/outputs/remote_smoke/sw_like_single/workflow_status.json`
- `experiments/main/pilot-hbn-extep-defectspace-001/outputs/remote_smoke/sw_like_single/remote_run_meta.txt`
- `experiments/main/pilot-hbn-extep-defectspace-001/outputs/remote_smoke/sw_like_single/hbn_extep_minimize.log`
- `experiments/main/pilot-hbn-extep-defectspace-001/outputs/remote_smoke/sw_like_single/hbn_monolayer_minimized.data`

## Config Paths

- `experiments/main/pilot-hbn-extep-defectspace-001/scripts/run_hbn_sw_like_single_remote.py`
- `experiments/main/pilot-hbn-extep-defectspace-001/scripts/remote_lammps_wrapper.sh`
- `experiments/main/pilot-hbn-extep-defectspace-001/outputs/remote_smoke/driver_summary.json`
- `experiments/main/pilot-hbn-extep-defectspace-001/outputs/remote_smoke/sw_like_single/config.normalized.json`

## Notes

- SW_BN_like is currently documented by the backend as a proof-of-concept bond-rotation-like seed rather than a calibrated h-BN defect model.
- Bending rigidity remains a placeholder 0.0 and is not used as a paper-facing comparison metric for this pilot.

## Evaluation Summary

- Comparability: All required baseline metric ids were populated and the atom/species-count integrity surface matched baseline exactly.

## Delivery Policy

- Research paper required: `True`
- Recommended next route: `analysis_or_write`
- Reason: Research paper mode is enabled. The run looks promising, so the next route should usually strengthen the evidence and move toward analysis or writing rather than stopping at the algorithm result alone.
