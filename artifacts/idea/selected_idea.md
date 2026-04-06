# Selected Idea Handoff

## Selected Route

`idea-da29eba2`: executable five-parameter ExTeP repaired-pilot child line with vacancy-split realism and explicit non-kinetic caveat.

## Two-Sentence Pitch

Keep ExTeP as the main line, but narrow the next round to the defect-mix contract the current repo can actually execute: `(rho_evt, beta_b, p_vbn, p_as, p_sw_like)` plus an explicit defect-site policy on the unchanged baseline-comparable surface. The next repaired pilot should test whether this narrower, literature-grounded defect mix clarifies the prior mixed fracture-strength signal without overstating unsupported charge-state or true-kinetics modeling.

## Why This Won

- It preserves the accepted baseline and metric contract.
- It fits the current code with small wiring work instead of a large refactor.
- It keeps XPFC/PFC alive as an auxiliary bridge without paying its current implementation cost now.
- It is more honest and defensible than carrying forward a broader kinetics-aware story that the repo cannot yet execute.

## Serious Alternatives And Why They Lost

- XPFC-primary pivot:
  not selected because the current trusted execution path and closest experiment evidence already live on ExTeP, so XPFC would spend more time reopening feasibility than improving evidence per run.
- True-kinetics or charge-state branch:
  not selected because the current repo does not expose explicit migration-barrier or charge-state activation machinery yet, so promoting that claim now would overstate implementation readiness.
- Broader repaired-pilot parent without further narrowing:
  not selected because the parent wording still carried more realism than the code can support today.

## Falsifiable Claim

If the repaired pilot uses the executable five-parameter defect mix on the unchanged `sw_bn_like_single` comparison surface, then the next run should produce a cleaner and more interpretable fracture-strength comparison against both the accepted baseline and the prior mixed-valid pilot, even if the headline metric improvement is modest.

## Minimal Experiment Contract

1. Freeze explicit values or ranges for `(rho_evt, beta_b, p_vbn, p_as, p_sw_like)` and the defect-site policy.
2. Wire the repaired-pilot runner templates through the extended defect-space builder.
3. Decide whether `fracture_strength` needs direct workflow-facing exposure.
4. Run one bounded smoke.
5. Launch one full repaired pilot on the unchanged baseline surface.

## Main Residual Risks

- Vacancy activation remains proxy-level rather than charge-state aware.
- On the accepted one-event comparison surface, a nominal five-parameter defect mix collapses into a categorical single-event realization unless the run contract is narrowed explicitly.
- The runner templates still need one clean config path into the extended defect-space builder.
- Fracture-strength output may still need a small workflow-facing patch.

## Evidence Pointers

- confirmed baseline: `hbn-local-poc-20260406 / sw_bn_like_single`
- prior trusted pilot verdict: `mixed_valid_pilot`
- active idea draft: `memory/ideas/idea-da29eba2/idea.md`
- literature survey: `artifacts/idea/literature_survey.md`
- extended defect builder: `src/optimization/hbn_defect_space.py`
- backend realization path: `src/multiscale_modules/workflow/hbn_extep_backend.py`

## Stage Handoff

The idea stage is complete for this line. Do not reopen broad route selection unless new evidence breaks baseline comparability, invalidates the five-parameter executable contract, or shows that the repaired pilot cannot be wired cleanly enough to run.

## Recommended Next Stage

`experiment`: encode the five-parameter contract into runnable inputs, write smoke and full-run plans, and launch the repaired pilot.
