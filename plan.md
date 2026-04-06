# PLAN

## 1. Objective

- move the selected alternative child idea `idea-0c4a58f8` from route selection into experiment-prep
- preserve the accepted h-BN baseline contract while replacing the failed categorical one-event `V_B` contract with a non-vacancy-biased repaired-pilot contract on the same one-event surface

## 2. Current Best-Supported Route

- incumbent:
  - continue the ExTeP h-BN line on the active child branch `idea-0c4a58f8`
  - keep the dedicated repaired-pilot scripts and the unchanged `sw_bn_like_single` comparison surface
  - launch the next main run as a one-event non-vacancy-biased repaired pilot that emphasizes `SW-like` and `antisite` controls and suppresses vacancy/divacancy load
- kept alive but not primary:
  - the earlier broader defect-space line as the evidence anchor that showed mild upside, but not as a loose multi-event claim surface
  - XPFC bridge as an auxiliary route
  - a future impurity-aware or true-kinetics extension as a later branch rather than the next main step
- rejected for now:
  - continuing the categorical `V_B` line with tighter tuning
  - immediately relaxing the accepted one-event comparison surface into a broad multi-event search
  - an immediate XPFC-primary pivot

## 3. Strongest Evidence

- confirmed baseline `hbn-local-poc-20260406` / `sw_bn_like_single`
- earlier broader defect-space pilot delivered the strongest measured positive signal so far: a modest modulus gain over baseline
- the latest center-gauged categorical `V_B` run is a clean negative result versus baseline on fracture strength, toughness, and formation-energy proxies, with only flat modulus
- the authoritative quest-level survey already covers the user-required `~30` directly usable papers
- the literature survey consistently warns that vacancy-heavy h-BN defects weaken mechanics and keeps PFC-to-MD style bridges scientifically alive only as auxiliary support
- the current repo can already represent:
  - total event density `rho_evt`
  - B/N split `beta_b`
  - pair fractions `p_vbn` and `p_as`
  - optional `p_sw_like`
  - site-policy knobs and fixed tensile protocol settings
- the current repo still does not expose impurity-aware chemistry, true charge-state activation, or species-aware XPFC inverse mapping, so those remain limitations rather than this round's executable claim

## 4. Current Blockers

- the new worktree handoff files still need to be synchronized to the non-vacancy route rather than the old `V_B` contract
- the repaired-pilot contract has not yet been rewritten around the selected `SW-like / antisite` emphasis
- the one-event surface may still realize a different single defect than the nominal fractions suggest, so a smoke-validation pass is required before the full remote pilot
- run-launch monitoring and fallback instructions still need to be rewritten in launch-facing wording for the new contract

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
  - `experiments/main/pilot-hbn-extep-repaired-001/scripts/run_hbn_repaired_remote.py`
- prior evidence anchors:
  - `experiments/main/pilot-hbn-extep-repaired-main-001/RUN.md`
  - `artifacts/idea/literature_survey.md`

## 6. Next Actions

1. rewrite the repaired-pilot contract around the selected non-vacancy-biased `SW-like / antisite` emphasis on the unchanged one-event surface
2. refresh launch, fallback, and monitoring notes around that new contract
3. run one bounded smoke to verify the realized defect identity and metric completeness
4. launch one full remote repaired pilot on the unchanged baseline surface
5. record and judge the resulting main experiment before any further route change

## 7. Success Criteria

- the active child line `idea-0c4a58f8` has current handoff files that match the selected non-vacancy route
- the repaired-pilot launch path stays baseline-comparable on all required metrics
- the smoke pass confirms which single defect was actually realized under the new contract
- the full repaired pilot is launched with a clear monitoring path and fallback story
- the next route choice can be defended as continue, branch, downgrade, or analysis without reviving unsupported impurity or XPFC-primary claims

## 8. Abandonment Or Downgrade Criteria

- the non-vacancy contract cannot be realized cleanly on the accepted one-event surface
- required metrics or comparability break during launch or monitoring
- the realized defect identity collapses back to a vacancy-dominant event despite the new contract
- the new repaired pilot again yields only ambiguous or weaker evidence without improving on the failed `V_B` child line
