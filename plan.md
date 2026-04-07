# PLAN

## 1. Objective

- move `idea-4f0e4927` from route selection into experiment-prep without widening the comparison surface
- preserve the accepted `sw_bn_like_single` baseline contract while turning the current `SW_BN_like` realization from a proof-of-concept seed into a more h-BN-specific calibrated experiment object

## 2. Current Best-Supported Route

- incumbent:
  - stay on the ExTeP executable line
  - keep the accepted one-event typed h-BN comparison surface unchanged
  - treat the next round as fracture-aware calibration of the `SW_BN_like` seed itself
  - focus the implementation on:
    - h-BN-specific bond-rotation geometry
    - placement / strain-context rules
    - explicit caveat cleanup around the current proof-of-concept seed
- kept alive but not primary:
  - an analysis-only package on `pilot-hbn-extep-repaired-main-002` if the next run later needs extra explanation
  - an impurity-aware or charge-state-aware branch if geometry calibration still fails
  - XPFC / PFC as auxiliary bridge material only
- rejected for now:
  - another broad family-level branch away from `SW_BN_like`
  - an immediate XPFC-primary pivot
  - direct writing from the current mixed-valid result

## 3. Strongest Evidence

- accepted baseline `hbn-local-poc-20260406` / `sw_bn_like_single` remains the canonical comparison anchor
- latest main run `pilot-hbn-extep-repaired-main-002` already proved:
  - `event_actual_total = 1`
  - realized `SW_BN_like = 1`
  - `youngs_modulus_gpa = 734.4140` vs baseline `728.8887`
  - `fracture_strength_gpa = 15.5577` vs baseline `16.2767`
- durable backend notes still say the current `SW_BN_like` geometry is a minimal bond-rotation-like proof-of-concept seed, not a calibrated h-BN defect model
- targeted literature recheck supports:
  - fracture-path and edge / placement sensitivity in monolayer h-BN
  - Stone-Wales-like motifs as plausible but context-sensitive structures
  - impurity-aware chemistry as relevant but still outside the current executable claim

## 4. Current Blockers

- this child worktree inherited stale non-vacancy-family launch notes instead of a calibration-first experiment contract
- the exact calibration targets are not yet written as a minimal code-change map
- no dedicated `run/*` branch exists yet for the next calibration-focused main run

## 5. Concrete Code And Config Touchpoints

- defect realization and geometry rules:
  - `src/multiscale_modules/workflow/hbn_extep_backend.py`
- defect-space config emission:
  - `src/optimization/hbn_defect_space.py`
- repaired-pilot contract and launcher:
  - `experiments/main/pilot-hbn-extep-repaired-001/scripts/repaired_pilot_contract.py`
  - `experiments/main/pilot-hbn-extep-repaired-001/scripts/run_hbn_repaired_remote.py`
- strongest prior evidence:
  - `../pilot-hbn-extep-repaired-main-002/experiments/main/pilot-hbn-extep-repaired-main-002/RUN.md`
  - `../pilot-hbn-extep-repaired-main-002/experiments/main/pilot-hbn-extep-repaired-main-002/RESULT.json`

## 6. Next Actions

1. write a minimal calibration map for the next round:
   - what changes in `SW_BN_like` geometry
   - what changes in placement / strain handling
   - what remains fixed in the accepted baseline surface
2. refresh the repaired-pilot contract and launcher notes around that calibration map
3. run one bounded local smoke to verify:
   - the revised contract still lands on `event_actual_total = 1`
   - the realized event still stays on the intended `SW_BN_like` surface
4. open one dedicated `run/*` branch for the calibrated main run
5. launch one full remote calibrated pilot and compare it against:
   - the accepted baseline
   - `pilot-hbn-extep-repaired-main-002`

## 7. Success Criteria

- this worktree's `PLAN.md` and `CHECKLIST.md` describe the calibration-first child line rather than the old family-selection branch
- the next smoke validates the revised `SW_BN_like` contract on the unchanged baseline surface
- the next main run can be judged directly on whether it improves or honestly explains the fracture-strength gap

## 8. Abandonment Or Downgrade Criteria

- the revised geometry or placement policy breaks comparability on the accepted one-event surface
- the next smoke can no longer realize a clean `SW_BN_like` one-event outcome
- calibration still leaves no plausible path to recover or explain fracture strength, in which case the line should branch toward impurity-aware chemistry or a different auxiliary bridge
