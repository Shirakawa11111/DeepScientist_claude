# PLAN

## 1. Objective

- move the selected child idea `idea-675c4b98` from idea closure into a launched main experiment
- preserve the accepted h-BN baseline contract while using the validated center-gauged categorical one-event `V_B` repaired-pilot contract for the first full scientific repaired pilot

## 2. Current Best-Supported Route

- incumbent:
  - continue the ExTeP h-BN line on the active child branch `idea-675c4b98`
  - keep the dedicated repaired-pilot scripts and the unchanged `sw_bn_like_single` comparison surface
  - launch the next main run as a center-gauged categorical one-event `V_B` repaired pilot with explicit `single_vacancy_mode=paired_center_gauge`
- kept alive but not primary:
  - the broader five-parameter mix as an entry-path validation fallback or future branch
  - the parent `idea-32fa3d35` line as the foundation that exposed the placement confound, but not as the final handoff surface
  - XPFC bridge as an auxiliary route
  - a future charge-state or true-kinetics extension as a later branch rather than the next main step
- rejected for now:
  - launching the full run under the old five-parameter mix wording
  - reopening broad route selection before the first clean full repaired pilot exists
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
- the authoritative quest-level survey already covers the user-required `~30` directly usable papers
- a targeted overlap recheck found ingredient-level neighbors, not a direct same-structure repaired-pilot route
- the current repo can already represent:
  - total event density `rho_evt`
  - B/N split `beta_b`
  - pair fractions `p_vbn` and `p_as`
  - optional `p_sw_like`
  - site-policy knobs and fixed tensile protocol settings
- the local scientific repaired-pilot smoke completed successfully and left durable outputs under `experiments/main/pilot-hbn-extep-repaired-001/outputs/local_smoke/`
- the smoke evidence shows:
  - `workflow_success = true`
  - `contract_kind = scientific_repaired_pilot`
  - `single_vacancy_mode = paired_center_gauge`
  - `event_actual_total = 1`
  - realized defect counts equal one `V_B` event on the accepted one-event surface
- the current repo still does not expose true charge-state activation or explicit migration-barrier kinetics, so those remain limitations rather than this round's executable claim

## 4. Current Blockers

- the active worktree handoff files still need to be synchronized to the latest `idea-675c4b98` smoke-validated contract
- the repaired pilot has not been launched yet, so there is still no new main-run result on the narrowed center-gauged categorical `V_B` line
- run-launch monitoring and fallback instructions still need to be finalized in launch-facing rather than idea-facing wording

## 5. Concrete Code And Config Touchpoints

- active code workspace:
  - use the current worktree `src/` tree as authoritative for experiment prep
- defect-mix config emission:
  - `src/optimization/hbn_defect_space.py`
- workflow-side config normalization:
  - `src/multiscale_modules/workflow/hbn_pipeline.py`
- backend-side defect realization:
  - `src/multiscale_modules/workflow/hbn_extep_backend.py`
- dedicated repaired-pilot path:
  - `experiments/main/pilot-hbn-extep-repaired-001/scripts/repaired_pilot_contract.py`
  - `experiments/main/pilot-hbn-extep-repaired-001/scripts/run_true_hbn_repaired_smoke_local.py`
  - `experiments/main/pilot-hbn-extep-repaired-001/scripts/run_hbn_repaired_remote.py`
- validated local smoke evidence:
  - `experiments/main/pilot-hbn-extep-repaired-001/outputs/local_smoke/smoke_result.json`
  - `experiments/main/pilot-hbn-extep-repaired-001/outputs/local_smoke/repaired_pilot_smoke/workflow_status.json`

## 6. Next Actions

1. finish syncing idea-stage handoff files and experiment control files to the smoke-validated `idea-675c4b98` contract
2. finalize launch, fallback, and monitoring notes around the validated center-gauged categorical one-event `V_B` contract
3. launch the first full repaired pilot on the unchanged baseline surface
4. record and judge the resulting main experiment before any new route change

## 7. Success Criteria

- the active child line `idea-675c4b98` has current handoff files that match the validated scientific smoke evidence
- the repaired-pilot launch path stays baseline-comparable on all required metrics
- the full repaired pilot is launched with a clear monitoring path and fallback story
- the next route choice can be defended as continue, branch, downgrade, or analysis without reviving unsupported kinetics claims

## 8. Abandonment Or Downgrade Criteria

- the full repaired pilot cannot be launched cleanly on the validated center-gauged contract
- required metrics or comparability break during launch or monitoring
- the narrowed repaired pilot again yields only ambiguous evidence without cleaner interpretability than the prior mixed-valid pilot
