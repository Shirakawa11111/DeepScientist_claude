---
id: idea-0c4a58f8
type: ideas
kind: idea
title: Non-vacancy ExTeP alternative with SW-like / antisite-biased one-event h-BN contract
quest_id: '002'
scope: quest
branch: idea/002-idea-0c4a58f8
worktree_root: /Users/bojingkai/Desktop/Oxford/DeepScientist/quests/002/.ds/worktrees/idea-idea-0c4a58f8
next_target: experiment stage: freeze a one-event non-vacancy-biased repaired-pilot contract using the existing sw-like and antisite controls, refresh plan/checklist around that contract, then run smoke followed by one full remote pilot on the unchanged baseline surface.
method_brief: Branch away from the failed vacancy-dominant child line while keeping ExTeP as the main executable path. Preserve the accepted one-event sw_bn_like_single metric contract and 30x30 typed h-BN surface, but replace the categorical V_B object with a stoichiometry-preserving non-vacancy-biased contract that emphasizes SW-like and antisite fractions and suppresses vacancy/divacancy load. Keep XPFC/PFC as auxiliary bridge material for later reconstruction or analysis instead of making it the main claim.
selection_scores:
  negative_result_alignment: 5
  metric_contract_fit: 5
  code_readiness: 5
  claim_defensibility: 4
  reuse_of_strongest_prior_signal: 4
  xpfc_primary_readiness: 1
mechanism_family: extep_hbn_nonvacancy_swlike_antisite_defect_prior_mainline
change_layer: method
source_lens: post_vb_negative_result_route_selection
foundation_ref:
  kind: run
  ref: pilot-hbn-extep-repaired-main-001
  branch: run/pilot-hbn-extep-repaired-main-001
  worktree_root: /Users/bojingkai/Desktop/Oxford/DeepScientist/quests/002/.ds/worktrees/pilot-hbn-extep-repaired-main-001
  run_id: pilot-hbn-extep-repaired-main-001
  label: Run `pilot-hbn-extep-repaired-main-001` on `run/pilot-hbn-extep-repaired-main-001`
foundation_reason: Use a branch alternative rather than another continue-line because the newest V_B branch has already delivered its main evidentiary value as a clean negative result. The alternative should reuse the same repaired-pilot infrastructure while stepping back to the broader defect-space logic supported by the earlier positive-ish ExTeP pilot, instead of inheriting the failed vacancy-only claim boundary.
lineage_intent: branch_alternative
created_at: '2026-04-06T23:39:17+00:00'
updated_at: '2026-04-06T23:39:17+00:00'
tags:
- branch:idea/002-idea-0c4a58f8
- next:experiment-stage-non-vacancy-repaired-pilot
- lineage:branch_alternative
- family:extep-hbn-nonvacancy-swlike-antisite-defect-prior-mainline
---
# Non-vacancy ExTeP Alternative With SW-like / Antisite-Biased One-Event h-BN Contract

## Problem

The first full center-gauged categorical one-event V_B repaired pilot completed cleanly and comparably, but it is worse than the accepted SW_BN_like single-defect baseline on fracture strength, toughness, and formation-energy proxies while Young's modulus is only flat. Literature and the earlier mixed-valid defect-space pilot both suggest the next line should not keep pushing a vacancy-dominant child branch. The current repo already supports SW-like and antisite fractions on the same one-event typed h-BN comparison surface, while XPFC is still too partial to become the primary line.

## Hypothesis

On the accepted one-event h-BN comparison surface, a non-vacancy-biased SW-like / antisite ExTeP contract will align better with the baseline's stronger mechanical profile than the failed categorical V_B child line, while staying within the currently executable typed h-BN workflow.

## Mechanism

Use the existing extended h-BN defect-space controls to bias the realized one-event defect away from vacancy-dominant damage and toward more stoichiometry-preserving SW-like / antisite motifs. The key mechanism is not a new solver: it is a narrower, literature-grounded contract on the same typed h-BN ExTeP pipeline and the same accepted metric surface. If that contract can realize a non-vacancy event cleanly, the next run should offer a fairer test of whether the earlier defect-space upside came from defect-family choice rather than from the later vacancy-only narrowing.

## Method Brief

Branch away from the failed vacancy-dominant child line while keeping ExTeP as the main executable path. Preserve the accepted one-event sw_bn_like_single metric contract and 30x30 typed h-BN surface, but replace the categorical V_B object with a stoichiometry-preserving non-vacancy-biased contract that emphasizes SW-like and antisite fractions and suppresses vacancy/divacancy load. Keep XPFC/PFC as auxiliary bridge material for later reconstruction or analysis instead of making it the main claim.

## Expected Gain

Recover a more defensible paper-facing line by moving away from vacancy-dominant damage, while preserving the exact accepted comparison surface and the already working remote execution path.

## Selection Scores

- negative_result_alignment: 5
- metric_contract_fit: 5
- code_readiness: 5
- claim_defensibility: 4
- reuse_of_strongest_prior_signal: 4
- xpfc_primary_readiness: 1

## Decision Reason

Winner: a non-vacancy-biased ExTeP alternative. It wins because the latest V_B run is a clean high-comparability negative result, the earlier broader defect-space pilot remains the strongest measured positive signal, the literature survey now covers about 30 usable papers and consistently warns that vacancy-heavy h-BN defects weaken mechanics, and the current code already exposes `p_as` and `p_sw_like` end-to-end on the accepted one-event surface. Not chosen: continuing the V_B line with tighter tuning, because both the latest run and the literature point the same way; promoting XPFC to the main line, because the current HBN XPFC PoC still evolves only the structural field while the chemistry field is effectively frozen and does not yet provide species-aware inverse mapping.

## Foundation

- Lineage Intent: `branch_alternative`
- Kind: `run`
- Ref: `pilot-hbn-extep-repaired-main-001`
- Branch: `run/pilot-hbn-extep-repaired-main-001`
- Worktree: `/Users/bojingkai/Desktop/Oxford/DeepScientist/quests/002/.ds/worktrees/pilot-hbn-extep-repaired-main-001`
- Reason: Use a branch alternative rather than another continue-line because the newest V_B branch has already delivered its main evidentiary value as a clean negative result. The alternative should reuse the same repaired-pilot infrastructure while stepping back to the broader defect-space logic supported by the earlier positive-ish ExTeP pilot, instead of inheriting the failed vacancy-only claim boundary.

## Risks

- The one-event surface may still collapse nominal SW-like / antisite fractions into a different realized single event, so the next experiment must verify realized defect identity explicitly.
- The current code can represent SW-like and antisite fractions, but impurity-sensitive h-BN chemistry remains out of scope for this line and should stay caveated.
- The earlier positive defect-space signal was mixed-valid rather than decisive, so the next branch should stay narrow and baseline-comparable rather than claim a broad win too early.

## Evidence Paths

- `experiments/main/pilot-hbn-extep-repaired-main-001/RUN.md`
- `artifacts/idea/literature_survey.md`
- `artifacts/status/method_scoreboard.json`
- `src/optimization/hbn_defect_space.py`
- `src/multiscale_modules/workflow/hbn_extep_backend.py`

## Next Target

Experiment stage: freeze a one-event non-vacancy-biased repaired-pilot contract using the existing SW-like and antisite controls, refresh plan/checklist around that contract, then run smoke followed by one full remote pilot on the unchanged baseline surface.
