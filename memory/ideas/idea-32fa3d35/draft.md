---
id: idea-32fa3d35-draft
type: ideas
kind: idea_draft
title: Center-gauged single-vacancy V_B repaired-pilot child line with explicit site-policy
  freeze Draft
idea_id: idea-32fa3d35
quest_id: '002'
scope: quest
branch: idea/002-idea-32fa3d35
worktree_root: /Users/bojingkai/Desktop/Oxford/DeepScientist/quests/002/.ds/worktrees/idea-idea-32fa3d35
next_target: 'experiment stage: write the explicit center-gauged single-vacancy contract
  into the repaired-pilot config path, update plan/checklist around smoke/fallback/full-run
  for that contract, and launch the first scientific repaired pilot on the unchanged
  baseline surface.'
method_brief: 'Continue the ExTeP repaired-pilot mainline with one stricter child
  round: keep the categorical one-event V_B contract, add explicit `single_vacancy_mode=paired_center_gauge`
  with the same central placement window already used for pair events, then write
  smoke, fallback, and full-run plans around that frozen site policy before launching
  the first scientific repaired pilot.'
selection_scores:
  baseline_comparability: 5
  code_honesty: 5
  execution_readiness: 5
  site_policy_confound_removal: 5
  novelty_scope: 2
mechanism_family: extep_hbn_single_event_vb_center_gauged_repaired_pilot
change_layer: method
source_lens: null
foundation_ref:
  kind: idea
  ref: idea-3ecf9a8c
  branch: idea/002-idea-3ecf9a8c
  worktree_root: /Users/bojingkai/Desktop/Oxford/DeepScientist/quests/002/.ds/worktrees/idea-idea-3ecf9a8c
  idea_id: idea-3ecf9a8c
  label: Idea `idea-3ecf9a8c` on `idea/002-idea-3ecf9a8c`
foundation_reason: null
lineage_intent: continue_line
created_at: '2026-04-06T22:39:33+00:00'
updated_at: '2026-04-06T22:39:33+00:00'
tags:
- branch:idea/002-idea-32fa3d35
- idea-draft
- lineage:continue_line
---
# Center-gauged single-vacancy V_B repaired-pilot child line with explicit site-policy freeze

## Executive Summary

The decisive evidence is now local and concrete. The backend implementation only applies ranked center-gauge selection to single vacancies when `single_vacancy_mode` is explicitly set, yet the repaired smoke contract currently sets only `pair_event_mode`. As a result, after pair events are skipped on the one-event surface, the remaining V_B selection falls back to shuffled available boron atoms. The realized smoke defect center `(35.427, 10.018)` lies outside the intended central placement window, so the current active line is still too loose for a clean full run. Freezing single-vacancy site policy is the strongest next move because it removes this confound without changing the accepted metric contract or execution path.

## Limitation / Bottleneck

The active child line `idea-3ecf9a8c` already narrowed the next scientific round to a single-event V_B repaired pilot, but the repaired smoke exposed one remaining contract ambiguity: the current site-policy config only sets `pair_event_mode=paired_center_gauge`. In the backend, that does not freeze single-vacancy placement, so the validated smoke realized one V_B event outside the intended central window. If this ambiguity is carried into the main run, defect placement will be confounded with defect identity and weaken comparability against the accepted single-event SW_BN_like baseline surface.

## Selected Claim

If the next child line explicitly freezes `single_vacancy_mode=paired_center_gauge` together with the existing central x/y placement window on the unchanged one-event comparison surface, then the first scientific repaired pilot will isolate the V_B-vs-SW-like defect-type question more honestly and avoid random site-placement drift.

## Theory and Method

Reuse the existing ranked center-gauge pair-selection logic already present in the backend, but apply it explicitly to single vacancies as well. Keep the accepted 30x30 one-event h-BN baseline surface, preserve the repaired-pilot workflow entrypoint and fracture-strength output, and treat the previous smoke only as path validation rather than as the final scientific site-policy contract.

## Method Brief

Continue the ExTeP repaired-pilot mainline with one stricter child round: keep the categorical one-event V_B contract, add explicit `single_vacancy_mode=paired_center_gauge` with the same central placement window already used for pair events, then write smoke, fallback, and full-run plans around that frozen site policy before launching the first scientific repaired pilot.

## Selection Scores

- baseline_comparability: 5
- code_honesty: 5
- execution_readiness: 5
- site_policy_confound_removal: 5
- novelty_scope: 2

## Diversity Tags

- Mechanism family: extep_hbn_single_event_vb_center_gauged_repaired_pilot
- Change layer: method
- Source lens: Not recorded

## Code-Level Change Plan

Reuse the existing ranked center-gauge pair-selection logic already present in the backend, but apply it explicitly to single vacancies as well. Keep the accepted 30x30 one-event h-BN baseline surface, preserve the repaired-pilot workflow entrypoint and fracture-strength output, and treat the previous smoke only as path validation rather than as the final scientific site-policy contract.

## Evaluation / Falsification Plan

This child line removes the last hidden site-policy confound with a minimal code-and-contract change. It preserves baseline comparability, keeps the working remote execution path, and makes the next repaired pilot interpretable as a defect-type comparison rather than a mixed defect-plus-placement change.

## Risks / Caveats / Implementation Notes

- A center-gauged single-vacancy policy is a comparability choice rather than a claim of full physical realism.
- If the repaired pilot still remains ambiguous, a later site-policy sweep may still be needed as supplementary analysis.
- The line remains incremental rather than novel.

## Evidence / References

- `src/multiscale_modules/workflow/hbn_extep_backend.py`
- `experiments/main/pilot-hbn-extep-repaired-001/scripts/repaired_pilot_contract.py`
- `experiments/main/pilot-hbn-extep-repaired-001/outputs/remote_smoke/repaired_pilot_smoke/config.normalized.json`
- `experiments/main/pilot-hbn-extep-repaired-001/outputs/remote_smoke/repaired_pilot_smoke/hbn_defect_centers.txt`
- `baselines/imported/hbn-local-poc-20260406/json/metric_contract.json`

## Foundation Choice

- Lineage intent: `continue_line`
- Foundation: `Idea `idea-3ecf9a8c` on `idea/002-idea-3ecf9a8c``
- Reason: Use the current active foundation.

## Next Target

experiment stage: write the explicit center-gauged single-vacancy contract into the repaired-pilot config path, update plan/checklist around smoke/fallback/full-run for that contract, and launch the first scientific repaired pilot on the unchanged baseline surface.
