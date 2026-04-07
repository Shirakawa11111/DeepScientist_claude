---
id: idea-704d84c5-draft
type: ideas
kind: idea_draft
title: Context-conditioned SW_BN_like continue line with explicit local-context placement
  on the unchanged h-BN surface Draft
idea_id: idea-704d84c5
quest_id: '002'
scope: quest
branch: idea/002-idea-704d84c5
worktree_root: /Users/bojingkai/Desktop/Oxford/DeepScientist/quests/002/.ds/worktrees/idea-idea-704d84c5
next_target: 'experiment stage: implement context-conditioned sw_bn_like geometry
  and placement in the backend realization layer, refresh plan.md and checklist.md
  around the narrower surrogate claim, validate with smoke on the unchanged one-event
  surface, then launch one full remote pilot and compare fracture strength, modulus,
  toughness, and formation proxies against both baseline and run-8b37a2d2.'
method_brief: 'Use the current run/run-8b37a2d2 result as the evidence anchor, keep
  the unchanged sw_bn_like_single metric contract, and define the next branch around
  context-conditioned SW_BN_like realization rather than a generic pristine-bulk Stone-Wales
  claim. The implementation target is the backend realization layer: explicit placement-policy
  and local-context constraints for SW_BN_like on the existing one-event typed h-BN
  surface, followed by smoke and one full remote pilot. Do not widen into new chemistry,
  true grain-boundary reconstruction, or an XPFC-primary route in this round.'
selection_scores:
  baseline_comparability: 5
  implementation_gap_addressing: 5
  literature_honesty: 5
  code_readiness: 4
  paper_defensibility: 4
  xpfc_primary_readiness: 1
mechanism_family: extep_hbn_context_conditioned_sw_bn_like_surrogate_continue_line
change_layer: method
source_lens: post_run_context_conditioned_sw_route_selection
foundation_ref:
  kind: run
  ref: run-8b37a2d2
  branch: run/run-8b37a2d2
  worktree_root: /Users/bojingkai/Desktop/Oxford/DeepScientist/quests/002/.ds/worktrees/idea-idea-4f0e4927
  run_id: run-8b37a2d2
  label: Run `run-8b37a2d2` on `run/run-8b37a2d2`
foundation_reason: Use the current active run branch as the foundation because it
  contains the strongest trusted evidence and the latest no-new-signal result diagnosed
  an implementation-plus-claim-boundary gap rather than a family-level invalidation.
  A continue-line child is cleaner than a sibling alternative because the next step
  is to narrow and realize the active SW_BN_like object honestly before abandoning
  it.
lineage_intent: continue_line
created_at: '2026-04-07T01:15:34+00:00'
updated_at: '2026-04-07T01:15:34+00:00'
tags:
- branch:idea/002-idea-704d84c5
- idea-draft
- lineage:continue_line
---
# Context-conditioned SW_BN_like continue line with explicit local-context placement on the unchanged h-BN surface

## Executive Summary

Winner: route_a_context_conditioned_sw_continue_line. It wins because the current active line is still the strongest measured and executable branch, but the latest rerun showed that a generic 'geometry calibration' story is too vague and not yet implemented. The literature cross-check also says Stone-Wales-like motifs in h-BN need explicit local-context caveats. Not chosen: route_b_antisite_shift_alternative, because it abandons the currently realized SW_BN_like=1 evidence line too early and still lacks stronger chemistry-aware execution support in the repo. Not chosen: route_c_xpfc_boundary_auxiliary_branch, because it is still better framed as a later auxiliary bridge than as the immediate next mainline.

## Limitation / Bottleneck

The calibrated rerun on run/run-8b37a2d2 was valid and fully comparable, but it produced no new scientific signal beyond the prior mixed-valid non-vacancy run because the branch diff did not yet change the backend realization of SW_BN_like geometry or placement. At the same time, the post-result literature cross-check tightened the physical boundary: Stone-Wales-like motifs in h-BN are more credible near grain boundaries, local strain, or chemically stabilized environments than as a generic isolated pristine-bulk single defect. The next research problem is therefore not whether to keep ExTeP at all, but whether the next child line should turn SW_BN_like into an explicitly context-conditioned surrogate on the unchanged one-event surface or abandon the family entirely.

## Selected Claim

If the next child line keeps the accepted one-event SW_BN_like comparison surface fixed but implements explicit local-context placement constraints and an explicit polycrystalline/strain-conditioned claim boundary, then the follow-up run can become both scientifically more honest and empirically more informative: it can either recover fracture strength relative to the current proof-of-concept seed or cleanly falsify SW_BN_like as the right active object on this contract.

## Theory and Method

Continue ExTeP as the main executable path and preserve the accepted typed h-BN one-event comparison surface. Replace the vague 'better calibrated SW_BN_like' story with a narrower context-conditioned surrogate: use defect_site_policy, ranked center-pair selection, and coordinate-window constraints as explicit local-context controls for SW_BN_like placement, while keeping the grain-boundary / strain-conditioning caveat explicit. Keep XPFC/PFC as auxiliary follow-up material rather than the next primary claim.

## Method Brief

Use the current run/run-8b37a2d2 result as the evidence anchor, keep the unchanged sw_bn_like_single metric contract, and define the next branch around context-conditioned SW_BN_like realization rather than a generic pristine-bulk Stone-Wales claim. The implementation target is the backend realization layer: explicit placement-policy and local-context constraints for SW_BN_like on the existing one-event typed h-BN surface, followed by smoke and one full remote pilot. Do not widen into new chemistry, true grain-boundary reconstruction, or an XPFC-primary route in this round.

## Selection Scores

- baseline_comparability: 5
- implementation_gap_addressing: 5
- literature_honesty: 5
- code_readiness: 4
- paper_defensibility: 4
- xpfc_primary_readiness: 1

## Diversity Tags

- Mechanism family: extep_hbn_context_conditioned_sw_bn_like_surrogate_continue_line
- Change layer: method
- Source lens: post_run_context_conditioned_sw_route_selection

## Code-Level Change Plan

Continue ExTeP as the main executable path and preserve the accepted typed h-BN one-event comparison surface. Replace the vague 'better calibrated SW_BN_like' story with a narrower context-conditioned surrogate: use defect_site_policy, ranked center-pair selection, and coordinate-window constraints as explicit local-context controls for SW_BN_like placement, while keeping the grain-boundary / strain-conditioning caveat explicit. Keep XPFC/PFC as auxiliary follow-up material rather than the next primary claim.

## Evaluation / Falsification Plan

Convert the current execution-path-only rerun into a genuinely new physics-touching child experiment while narrowing the paper claim to something the repo and literature can both support. If successful, the next run should either improve fracture strength on the unchanged comparison surface or give a much sharper negative result that justifies abandoning SW_BN_like as the active main object.

## Risks / Caveats / Implementation Notes

- None recorded yet.

## Evidence / References

- `artifacts/idea/literature_survey.md`
- `artifacts/idea/route_selection.md`
- `experiments/main/run-8b37a2d2/RESULT.json`

## Foundation Choice

- Lineage intent: `continue_line`
- Foundation: `Run `run-8b37a2d2` on `run/run-8b37a2d2``
- Reason: Use the current active run branch as the foundation because it contains the strongest trusted evidence and the latest no-new-signal result diagnosed an implementation-plus-claim-boundary gap rather than a family-level invalidation. A continue-line child is cleaner than a sibling alternative because the next step is to narrow and realize the active SW_BN_like object honestly before abandoning it.

## Next Target

experiment stage: implement context-conditioned sw_bn_like geometry and placement in the backend realization layer, refresh plan.md and checklist.md around the narrower surrogate claim, validate with smoke on the unchanged one-event surface, then launch one full remote pilot and compare fracture strength, modulus, toughness, and formation proxies against both baseline and run-8b37a2d2.
