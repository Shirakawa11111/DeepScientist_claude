# PLAN

## 1. Objective

- move `idea-704d84c5` from route selection into experiment-prep without widening the accepted one-event h-BN comparison surface
- preserve the accepted `sw_bn_like_single` baseline contract while narrowing `SW_BN_like` into a context-conditioned surrogate with explicit local-context placement rather than a generic pristine-bulk Stone-Wales claim

## 2. Current Best-Supported Route

- incumbent:
  - stay on the ExTeP executable line
  - keep the accepted one-event typed h-BN comparison surface unchanged
  - treat the next round as a context-conditioned `SW_BN_like` surrogate implementation on the unchanged surface
  - focus the implementation on:
    - explicit placement-policy constraints in `defect_site_policy`
    - ranked local-context selection for `SW_BN_like`
    - explicit caveat cleanup so the claim stays polycrystalline / strain-conditioned rather than pristine-bulk
- kept alive but not primary:
  - an antisite-shift sibling if the context-conditioned surrogate still fails cleanly
  - an XPFC / PFC auxiliary boundary-aware bridge if a later follow-up needs richer local context than ExTeP can express
  - XPFC / PFC as auxiliary bridge material only
- rejected for now:
  - another vague calibration rerun that still leaves backend realization unchanged
  - an immediate XPFC-primary pivot
  - a pristine-bulk `SW_BN_like` paper claim

## 3. Strongest Evidence

- accepted baseline `hbn-local-poc-20260406` / `sw_bn_like_single` remains the canonical comparison anchor
- latest main run `run-8b37a2d2` already proved:
  - the current calibration rerun is trustworthy and fully comparable
  - `event_actual_total = 1`
  - realized `SW_BN_like = 1`
  - `youngs_modulus_gpa = 734.4140` vs baseline `728.8887`
  - `fracture_strength_gpa = 15.5577` vs baseline `16.2767`
  - no metric moved beyond the earlier mixed-valid non-vacancy run because the backend realization layer was still unchanged
- durable backend notes still say the current `SW_BN_like` geometry is a minimal bond-rotation-like proof-of-concept seed, not a calibrated h-BN defect model
- targeted literature recheck supports:
  - Stone-Wales-like motifs in h-BN are more credible near grain boundaries, local strain, or chemically stabilized environments than as generic isolated pristine-bulk defects
  - defect type strongly changes fracture and modulus behavior, so a generic SW enrichment claim is not defensible
  - impurity-aware chemistry and true grain-boundary reconstruction remain relevant but still outside the current executable claim

## 4. Active Constraints And Comparability

- keep the accepted one-event typed h-BN surface fixed
- keep all required baseline metrics unchanged
- do not introduce new chemistry, new datasets, or a new evaluation regime
- only use local-context controls that the current repo can actually implement now
- treat XPFC / PFC as auxiliary only in this round

## 5. Current Blockers

- the new worktree control files still need to be aligned to the selected context-conditioned surrogate line
- no dedicated `run/*` branch exists yet for the next context-conditioned main run
- the backend realization layer still lacks the explicit local-context placement policy that the new idea now requires

## 6. Concrete Code And Config Touchpoints

- defect realization and geometry rules:
  - `src/multiscale_modules/workflow/hbn_extep_backend.py`
- defect-space config emission:
  - `src/optimization/hbn_defect_space.py`
- run/result evidence:
  - `../idea-idea-4f0e4927/experiments/main/run-8b37a2d2/RUN.md`
  - `../idea-idea-4f0e4927/experiments/main/run-8b37a2d2/RESULT.json`
- route-selection evidence:
  - `artifacts/idea/route_selection.md`
  - `artifacts/idea/literature_survey.md`

## 7. Next Actions

1. rewrite `CHECKLIST.md` and `status.md` so they match `idea-704d84c5` rather than the older calibration line
2. define the exact backend/code change map for context-conditioned `SW_BN_like` placement on the unchanged one-event surface
3. run one bounded smoke to verify:
   - the revised contract still lands on `event_actual_total = 1`
   - the realized event still stays on the intended `SW_BN_like` surface
   - the new local-context controls are actually active in realization rather than only in launcher metadata
4. open one dedicated `run/*` branch for the next context-conditioned main run
5. launch one full remote pilot and compare it against:
   - the accepted baseline
   - `run-8b37a2d2`

## 8. Success Criteria

- this worktree's `plan.md`, `CHECKLIST.md`, and `status.md` all describe the context-conditioned surrogate line rather than the older calibration child
- the next smoke validates the revised `SW_BN_like` contract on the unchanged baseline surface
- the next main run can be judged directly on whether the narrower surrogate either improves or cleanly falsifies the fracture-strength story

## 9. Abandonment Or Downgrade Criteria

- the revised geometry or placement policy breaks comparability on the accepted one-event surface
- the next smoke can no longer realize a clean `SW_BN_like` one-event outcome
- the context-conditioned surrogate still leaves no plausible path to recover or explain fracture strength, in which case the line should branch away from `SW_BN_like` rather than spending more compute on another vague rerun
