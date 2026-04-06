# Selected Idea Handoff

## Selected Route

`idea-675c4b98`: contract-locked center-gauged single-vacancy `V_B` repaired-pilot line with an interpretability-first claim boundary.

## Two-Sentence Pitch

Keep ExTeP as the main line, but freeze the next scientific round around the narrower contract the current repo has now validated locally: a center-gauged categorical one-event `V_B` repaired pilot on the unchanged `sw_bn_like_single` surface. The next full repaired pilot should test whether this cleaner object produces a more interpretable fracture-strength comparison against both the accepted baseline and the prior mixed-valid ExTeP pilot.

## Why This Won

- It preserves the accepted baseline and all required comparison metrics.
- It matches the latest scientific smoke evidence instead of the older five-parameter wording.
- The current backend and repaired-pilot scripts already execute this contract with explicit `single_vacancy_mode=paired_center_gauge`.
- It removes the last avoidable ambiguity between defect identity and placement before the first full repaired pilot.

## Serious Alternatives And Why They Lost

- direct handoff from `idea-32fa3d35` without one more contract-locking child:
  not selected because the scientific object would still stay partly implicit even though the backend already supported the cleaner path.
- five-parameter repaired-pilot wording as the main claim:
  not selected because the accepted one-event surface and the validated smoke both collapse that nominal mix into one realized `V_B` event, so keeping the broader wording would be less honest than the measured behavior.
- true-kinetics or charge-state branch:
  not selected because the repo still does not expose explicit migration-barrier or charge-state activation machinery, so that route would overstate readiness before the next comparable result exists.
- XPFC-primary pivot:
  not selected because the strongest trusted execution path and current measured evidence still live on ExTeP.

## Falsifiable Claim

If the repaired pilot uses the validated center-gauged categorical one-event `V_B` contract on the unchanged `sw_bn_like_single` comparison surface, then the next full run should yield a cleaner and more interpretable fracture-strength comparison than the prior mixed-valid pilot, even if the headline metric gain stays modest.

## Minimal Experiment Contract

1. Keep the scientific repaired-pilot default at `(rho_evt, beta_b, p_vbn, p_as, p_sw_like) = (1/1799, 0.95, 0, 0, 0)` on the accepted one-event surface.
2. Preserve `single_vacancy_mode=paired_center_gauge` and the existing center window already validated by the scientific smoke path.
3. Refresh `PLAN.md` and `CHECKLIST.md` so the remaining work is launch-oriented rather than contract-definition work.
4. Launch one full repaired pilot on the unchanged baseline surface.
5. Compare fracture strength and the other required metrics against both the accepted baseline and the prior mixed-valid pilot.

## Main Residual Risks

- The line remains incremental rather than mechanism-novel.
- True charge-state activation and explicit migration-barrier kinetics are still outside the executable contract.
- The full repaired pilot may still return an ambiguous signal even though the contract is now cleaner.

## Evidence Pointers

- confirmed baseline: `hbn-local-poc-20260406 / sw_bn_like_single`
- active idea draft: `memory/ideas/idea-675c4b98/idea.md`
- local scientific smoke summary: `experiments/main/pilot-hbn-extep-repaired-001/outputs/local_smoke/smoke_result.json`
- local scientific smoke status: `experiments/main/pilot-hbn-extep-repaired-001/outputs/local_smoke/repaired_pilot_smoke/workflow_status.json`
- local scientific smoke contract: `experiments/main/pilot-hbn-extep-repaired-001/outputs/local_smoke/repaired_pilot_smoke/config.normalized.json`
- local scientific smoke realized defect center: `experiments/main/pilot-hbn-extep-repaired-001/outputs/local_smoke/repaired_pilot_smoke/hbn_defect_centers.txt`
- literature survey: `artifacts/idea/literature_survey.md`
- backend realization path: `src/multiscale_modules/workflow/hbn_extep_backend.py`

## Stage Handoff

The idea stage is complete for this line. Do not reopen broad route selection unless new evidence breaks baseline comparability, invalidates the center-gauged categorical `V_B` contract, or shows that the full repaired pilot cannot be launched cleanly enough to trust.

## Recommended Next Stage

`experiment`: keep the validated center-gauged categorical `V_B` contract fixed, finish the launch-facing control files, and start the first full scientific repaired pilot.
