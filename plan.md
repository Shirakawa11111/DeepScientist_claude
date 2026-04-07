# PLAN

## 1. Objective

- close `idea-0c4a58f8` as a completed non-vacancy proof round instead of leaving it in stale experiment-prep mode
- convert the mixed-valid `SW_BN_like` main result into one new child idea that targets the remaining fracture-strength gap without breaking the accepted baseline comparison contract

## 2. Current Best-Supported Route

- incumbent:
  - create a `continue_line` child from `run/pilot-hbn-extep-repaired-main-002`
  - keep ExTeP as the main executable path and keep the accepted `sw_bn_like_single` comparison surface unchanged
  - narrow the next round from broad "non-vacancy vs vacancy" routing to fracture-aware calibration of the `SW_BN_like` seed itself
  - focus the next branch on h-BN-specific bond-rotation geometry, placement sensitivity, and paper-facing caveats around the current proof-of-concept seed
- kept alive but not primary:
  - a diagnostic analysis package on the current run if the next branch later needs support for the fracture-strength gap
  - an impurity-aware or charge-state-aware branch if the calibrated `SW_BN_like` line still cannot recover headline mechanics
  - XPFC / PFC as an auxiliary bridge rather than the next main claim
- rejected for now:
  - reopening vacancy-heavy routing after the non-vacancy run already repaired most of the previous failure pattern
  - an immediate XPFC-primary pivot
  - writing directly from the current mixed-valid result without one more direction-tightening pass

## 3. Strongest Evidence

- accepted baseline `hbn-local-poc-20260406` / `sw_bn_like_single` remains unchanged, with `fracture_strength_gpa = 16.276708`
- the latest main run `pilot-hbn-extep-repaired-main-002` completed cleanly and comparably with:
  - `youngs_modulus_gpa = 734.4140` vs baseline `728.8887` (`+5.5253`)
  - `fracture_strength_gpa = 15.5577` vs baseline `16.2767` (`-0.7190`)
  - slight toughness improvement and effectively flat formation energy
- the realized defect stayed on the intended surface with `event_actual_total = 1` and `SW_BN_like = 1`, so the non-vacancy family choice is no longer the main unresolved question
- durable backend notes still describe the current `SW_BN_like` construction as a minimal bond-rotation-like proof-of-concept seed rather than a calibrated h-BN defect model
- targeted literature recheck now points in the same direction:
  - h-BN fracture is orientation- and crack-path-sensitive rather than a single scalar defect-family story
  - Stone-Wales-like motifs in h-BN are plausible near strained or grain-boundary environments but carry high formation energy and need placement-aware interpretation
  - impurity-sensitive defect chemistry remains scientifically relevant but is not yet executable in the current repo

## 4. Current Blockers

- current branch control files still describe an unlaunched repaired pilot instead of a completed mixed-valid main result
- no child idea has yet been submitted that turns the new mixed-valid run into the next measurable direction
- the remaining headline weakness is still under-explained because the current `SW_BN_like` geometry and placement are only proof-of-concept

## 5. Concrete Code And Config Touchpoints

- defect realization and geometry rules:
  - `src/multiscale_modules/workflow/hbn_extep_backend.py`
- defect-space config emission:
  - `src/optimization/hbn_defect_space.py`
- repaired-pilot contract and launcher:
  - `experiments/main/pilot-hbn-extep-repaired-001/scripts/repaired_pilot_contract.py`
  - `experiments/main/pilot-hbn-extep-repaired-001/scripts/run_hbn_repaired_remote.py`
- strongest measured evidence:
  - `../pilot-hbn-extep-repaired-main-002/experiments/main/pilot-hbn-extep-repaired-main-002/RUN.md`
  - `../pilot-hbn-extep-repaired-main-002/experiments/main/pilot-hbn-extep-repaired-main-002/RESULT.json`
- literature anchor for this route pass:
  - `artifacts/idea/literature_survey.md`

## 6. Next Actions

1. update the current branch survey and status files so they match the completed `SW_BN_like` main result
2. submit one new `continue_line` child idea from `run/pilot-hbn-extep-repaired-main-002`
3. hand off that child idea into `experiment` with a calibration-first contract:
   - keep the baseline surface fixed
   - calibrate `SW_BN_like` geometry / placement before widening defect chemistry
   - require the next run to improve or at least explain the fracture-strength gap

## 7. Success Criteria

- the current branch no longer claims that the repaired pilot is still unlaunched
- the survey explicitly records reused coverage, this-pass additions, and still-missing overlaps for the resumed idea pass
- one new child idea exists with a clear `continue_line` rationale from the mixed-valid non-vacancy run
- the next experiment handoff is specific enough that a later agent can implement it without reopening broad route selection

## 8. Abandonment Or Downgrade Criteria

- if the literature or durable code evidence shows that a calibrated `SW_BN_like` continuation would still be scientifically weaker than an impurity-aware or XPFC-assisted alternative
- if the next branch would require a new dataset, broken comparability, or chemistry mechanisms the repo cannot execute honestly
- if the fracture-strength gap can only be explained as a fundamental limitation of the current proof-of-concept seed rather than a calibratable modeling choice
