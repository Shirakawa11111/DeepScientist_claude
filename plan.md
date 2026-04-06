# PLAN

## 1. Objective

- move the selected child idea `idea-3ecf9a8c` into experiment preparation without reopening broad route selection unnecessarily
- preserve the accepted h-BN baseline contract while translating the post-smoke single-event `V_B` contract into a runnable full-run plan

## 2. Current Best-Supported Route

- incumbent:
  - continue the ExTeP h-BN line on the active child branch `idea-3ecf9a8c`
  - keep the newly validated repaired-pilot scripts, but freeze the next scientific round as a categorical one-event `V_B` pilot on the unchanged comparison surface
- kept alive but not primary:
  - the broader five-parameter mix as a smoke-validation or future-branch surface
  - XPFC bridge as an auxiliary route
  - a future charge-state or true-kinetics extension as a later branch rather than the next main step
- rejected for now:
  - launching the full run under the old five-parameter mix wording
  - immediately relaxing the accepted one-event comparison surface into a multi-event mix
  - an immediate refactor-first true-kinetics line
  - an immediate XPFC-primary pivot

## 3. Strongest Evidence

- confirmed baseline `hbn-local-poc-20260406` / `sw_bn_like_single`
- first remote pilot recorded as `mixed_valid_pilot`
- mixed signal from the first pilot:
  - modulus improved slightly
  - toughness improved slightly
  - fracture strength dropped versus baseline
- the authoritative quest-level survey already covers the user-required `~30` directly usable papers; the smaller local worktree cache is only a partial mirror
- a targeted overlap recheck found ingredient-level neighbors, not a direct same-structure repaired-pilot route
- the current repo can already represent:
  - total event density `rho_evt`
  - B/N split `beta_b`
  - pair fractions `p_vbn` and `p_as`
  - optional `p_sw_like`
  - site-policy knobs and fixed tensile protocol settings
- the dedicated repaired-pilot smoke succeeded end-to-end and exposed `fracture_strength` in workflow objectives
- the same smoke realized `event_actual_total = 1` and a single `V_B` event, confirming that the accepted one-event surface collapses a nominal mix into a categorical defect choice
- the current repo does not yet expose true charge-state activation or explicit migration-barrier kinetics, so those belong in limitations or a future branch rather than this executable contract

## 4. Current Blockers

- the final scientific repaired-pilot contract still needs to be frozen around the categorical one-event `V_B` interpretation rather than the older pseudo-mix wording
- defect-site policy still needs one explicit scientific decision for the final repaired pilot rather than only the smoke-validation preset
- smoke, fallback, and full-run plans still need to be finalized around the narrowed categorical contract

## 5. Concrete Code And Config Touchpoints

- active code workspace:
  - use the current worktree `src/` tree as authoritative for experiment prep
- defect-mix config emission:
  - `src/optimization/hbn_defect_space.py`
  - already exposes the extended five-parameter defect-mix surface used by the new child line
- workflow-side config normalization:
  - `src/multiscale_modules/workflow/hbn_pipeline.py`
  - validates defect-family parameters and derived fields before the run starts
- backend-side defect realization:
  - `src/multiscale_modules/workflow/hbn_extep_backend.py`
  - applies `V_B`, `V_N`, `V_BN`, antisite, and `SW_BN_like` events from derived fractions
  - already supports site-policy and protocol knobs needed for the repaired pilot
- reusable runner and smoke templates from the prior pilot:
  - `experiments/main/pilot-hbn-extep-defectspace-001/scripts/run_true_hbn_sw_like_single_smoke_local_20260406.py`
  - `experiments/main/pilot-hbn-extep-defectspace-001/scripts/run_hbn_sw_like_single_remote.py`
  - `experiments/main/pilot-hbn-extep-defectspace-001/outputs/remote_smoke/sw_like_single/config.normalized.json`
- dedicated repaired-pilot path:
  - `experiments/main/pilot-hbn-extep-repaired-001/scripts/repaired_pilot_contract.py`
  - `experiments/main/pilot-hbn-extep-repaired-001/scripts/run_true_hbn_repaired_smoke_local.py`
  - `experiments/main/pilot-hbn-extep-repaired-001/scripts/run_hbn_repaired_remote.py`

## 6. Next Actions

1. freeze the final scientific `V_B` single-event contract and site policy for `idea-3ecf9a8c`
2. write smoke, fallback, and full-run plans around that categorical contract on the dedicated repaired-pilot scripts
3. launch the first scientific repaired pilot on the narrowed contract
4. re-run route judgment from the first scientific repaired-pilot result

## 7. Success Criteria

- the selected child line `idea-3ecf9a8c` has current `PLAN.md` and `CHECKLIST.md` that match the real next run
- the repaired-pilot contract is explicit, categorical, and traceable to the recovered literature neighborhood plus the validated smoke evidence
- the runner wiring is concrete enough that the run can be launched from dedicated quest-local scripts instead of ad hoc commands
- the repaired pilot remains baseline-comparable on all required metrics
- the next route choice can be defended as continue, branch, or downgrade without overclaiming unsupported kinetics

## 8. Abandonment Or Downgrade Criteria

- the defect-mix repair still collapses into graphene-like heuristics after contract writing
- the required runner wiring exposes a comparability break or an unfixed metric gap
- the repaired pilot again yields only ambiguous evidence without cleaner interpretability than the prior mixed-valid pilot
