# PLAN

## 1. Objective

- move the selected child idea `idea-836a4bbe` into experiment preparation while reusing the authoritative quest-level `~30` paper survey
- preserve the accepted h-BN baseline contract while translating the executable repaired-pilot defect contract into runnable inputs and plans

## 2. Current Best-Supported Route

- incumbent:
  - continue the ExTeP h-BN line on the active child branch `idea-836a4bbe`
  - keep `idea-5448dd5d` as the literature-grounded parent, but freeze the current round as an experiment-facing repaired-pilot contract: h-BN defect taxonomy, vacancy-state realism, and grain-boundary motion constraints on the unchanged comparison surface
- kept alive but not primary:
  - XPFC bridge as an auxiliary route
- rejected for now:
  - immediate XPFC-primary pivot
  - a robustness-only line as the main claim

## 3. Strongest Evidence

- confirmed baseline `hbn-local-poc-20260406` / `sw_bn_like_single`
- first remote pilot recorded as `mixed_valid_pilot`
- mixed signal from the first pilot:
  - modulus improved slightly
  - toughness improved slightly
  - fracture strength dropped versus baseline
- the latest scout delta narrowed the next honest repair package to three layers:
  - richer h-BN defect taxonomy
  - active-vacancy realism instead of one-to-one vacancy assumptions
  - kinetics-aware defect and grain-boundary motion constraints
- the authoritative quest-level survey already covers the user-required `~30` directly usable papers; the smaller local worktree cache is only a partial mirror
- the selected child idea `idea-836a4bbe` and paper-outline seed `outline-002` are already recorded durably

## 4. Current Blockers

- the repaired-pilot parameter contract is not written yet: defect-family choices, active-vacancy fractioning, and kinetics constraints are still literature notes rather than executable settings
- smoke, fallback, and full-run plans are still incomplete for the repaired pilot
- the experiment-facing config still needs one clean mapping from the repaired defect contract into the existing ExTeP runner templates

## 5. Concrete Code And Config Touchpoints

- active code workspace:
  - use the current worktree `src/` tree as authoritative for experiment prep; the quest root itself does not expose a parallel `src/` tree
- defect-prior config emission:
  - `src/optimization/hbn_defect_space.py`
  - emits `defect_event_density_range`, `defect_family_parameters`, `derived_defect_fractions`, and `derived_defect_metrics`
  - already exposes the extended `sw_like_fraction` path needed for the repaired pilot
- workflow-side config normalization:
  - `src/multiscale_modules/workflow/hbn_pipeline.py`
  - validates `defect_event_density_range`, `defect_family_parameters`, and optional derived fields before the run starts
- backend-side defect realization:
  - `src/multiscale_modules/workflow/hbn_extep_backend.py`
  - applies `V_B`, `V_N`, `V_BN`, antisite, and `SW_BN_like` events
  - already reads `single_vacancy_mode` and `pair_event_mode`, so kinetics-aware site policy can be threaded here without inventing a new execution surface
- reusable runner and smoke templates from the prior pilot:
  - `experiments/main/pilot-hbn-extep-defectspace-001/scripts/run_true_hbn_sw_like_single_smoke_local_20260406.py`
  - `experiments/main/pilot-hbn-extep-defectspace-001/scripts/run_hbn_sw_like_single_remote.py`
  - `experiments/main/pilot-hbn-extep-defectspace-001/outputs/remote_smoke/sw_like_single/config.normalized.json`
  - these give the concrete command and config shape to adapt for the repaired pilot rather than starting from a blank runner

## 6. Next Actions

1. convert the recovered literature neighborhood into an explicit defect-family / vacancy-state / kinetics contract for `idea-836a4bbe`
2. adapt the prior pilot runner templates to a repaired-pilot config that uses the extended defect-prior surface instead of the single `SW_BN_like` case
3. write the smoke, fallback, and full-run plans for the repaired pilot
4. run a bounded smoke for the repaired pilot
5. launch the full repaired pilot and re-run route judgment

## 7. Success Criteria

- the selected child line `idea-836a4bbe` has current `PLAN.md` and `CHECKLIST.md` that match the real next run instead of the parent line
- the current child line explicitly reuses the recovered `~30` paper neighborhood rather than the smaller local cache mirror
- the defect-family / vacancy-state / kinetics redesign is explicit and traceable to literature
- the repaired-pilot touchpoints are explicit enough that the run can be launched from adapted quest-local templates instead of ad hoc commands
- the repaired pilot remains baseline-comparable on all required metrics
- the next route choice can be defended as continue, branch, or downgrade without hand-waving

## 8. Abandonment Or Downgrade Criteria

- targeted overlap checks against the recovered literature neighborhood show the current line is too derivative or weaker than a nearby alternative
- the defect-prior repair still collapses into graphene-like heuristics after contract writing
- the repaired pilot cannot preserve comparability or again yields only ambiguous evidence without a cleaner mechanism story
