---
id: idea-9b37276b-draft
type: ideas
kind: idea_draft
title: Literature-grounded ExTeP h-BN defect-space mainline with XPFC auxiliary bridge
  Draft
idea_id: idea-9b37276b
quest_id: '002'
scope: quest
branch: idea/002-idea-9b37276b
worktree_root: /Users/bojingkai/Desktop/Oxford/DeepScientist/quests/002/.ds/worktrees/idea-idea-9b37276b
next_target: 'experiment stage: implement a literature-grounded h-bn defect-family
  / prior contract, preserve all required baseline metrics, and run the first baseline-comparable
  pilot or main run on the user-provided remote 64 mpi x 2 omp lammps route.'
method_brief: 'Mainline: literature-grounded ExTeP defect-space search under the accepted
  h-BN metric contract. Auxiliary only: XPFC `n + eta` bridge for structure generation
  or ablation after the mainline is stable. Rejected-for-now: current single-field
  or full binary XPFC as the first primary claim.'
selection_scores:
  claim_defensibility: 5
  code_readiness: 5
  metric_contract_fit: 5
  evidence_per_run: 5
  xpfc_primary_readiness: 2
mechanism_family: extep_defect_space_mainline
change_layer: method
source_lens: null
foundation_ref:
  kind: current_head
  ref: main
  branch: main
  worktree_root: /Users/bojingkai/Desktop/Oxford/DeepScientist/quests/002
  label: Current head `main`
foundation_reason: No durable idea branch exists yet, so the confirmed baseline and
  current main quest line are the cleanest foundation. This route reuses the strongest
  verified typed h-BN execution path already present in the repo.
lineage_intent: continue_line
created_at: '2026-04-06T19:04:44+00:00'
updated_at: '2026-04-06T19:04:44+00:00'
tags:
- branch:idea/002-idea-9b37276b
- idea-draft
- lineage:continue_line
---
# Literature-grounded ExTeP h-BN defect-space mainline with XPFC auxiliary bridge

## Executive Summary

After expanding the neighborhood to about 30 usable papers and re-reading the local migration audits, this route dominates the alternatives on claim defensibility, code readiness, metric-contract compatibility, and expected evidence-per-run. The direct h-BN / graphene-hBN PFC papers support XPFC as a bridge or sample generator, but not as the strongest first primary line for mechanical defect optimization.

## Limitation / Bottleneck

The quest now has a trusted typed h-BN LAMMPS baseline, but the next mainline is still unresolved. The current repo contains a runnable ExTeP-centered typed h-BN defect workflow and only a partial `n + eta` XPFC bridge. The main research problem is to choose the first paper-worthy experiment family without overstating the current chemistry fidelity of the XPFC path.

## Selected Claim

If the first mainline keeps ExTeP as the primary typed h-BN defect-space engine and redesigns defect families and priors from the expanded h-BN literature while preserving the accepted baseline metric contract, then the project can produce a defensible baseline-comparable main experiment faster and with less scientific risk than promoting XPFC to the primary line immediately.

## Theory and Method

Use the typed h-BN ExTeP backend as the main experiment family, replace graphene-transferred defect heuristics with literature-grounded h-BN vacancy / grain-boundary / impurity-aware priors, preserve the accepted mechanical and formation-proxy metric surface, and keep the current `n + eta` XPFC path only as an auxiliary generator, reconstruction prior, or later ablation.

## Method Brief

Mainline: literature-grounded ExTeP defect-space search under the accepted h-BN metric contract. Auxiliary only: XPFC `n + eta` bridge for structure generation or ablation after the mainline is stable. Rejected-for-now: current single-field or full binary XPFC as the first primary claim.

## Selection Scores

- claim_defensibility: 5
- code_readiness: 5
- metric_contract_fit: 5
- evidence_per_run: 5
- xpfc_primary_readiness: 2

## Diversity Tags

- Mechanism family: extep_defect_space_mainline
- Change layer: method
- Source lens: Not recorded

## Code-Level Change Plan

Use the typed h-BN ExTeP backend as the main experiment family, replace graphene-transferred defect heuristics with literature-grounded h-BN vacancy / grain-boundary / impurity-aware priors, preserve the accepted mechanical and formation-proxy metric surface, and keep the current `n + eta` XPFC path only as an auxiliary generator, reconstruction prior, or later ablation.

## Evaluation / Falsification Plan

Highest evidence-per-run under the current repo and server constraints; keeps direct compatibility with the trusted baseline and its required metrics; gives the cleanest path to a first paper-facing main experiment while preserving room for later XPFC supplementary analysis.

## Risks / Caveats / Implementation Notes

- ExTeP defect semantics still need cleanup from graphene-transferred assumptions.
- Formation energy remains a proxy surface.
- Impurity-sensitive h-BN defect chemistry may require broader priors than clean native defects only.
- The XPFC bridge remains too immature for primary-claim use.

## Evidence / References

- `artifacts/idea/literature_survey.md`
- `artifacts/idea/route_selection.md`
- `baselines/imported/hbn-local-poc-20260406/json/metric_contract.json`

## Foundation Choice

- Lineage intent: `continue_line`
- Foundation: `Current head `main``
- Reason: No durable idea branch exists yet, so the confirmed baseline and current main quest line are the cleanest foundation. This route reuses the strongest verified typed h-BN execution path already present in the repo.

## Next Target

experiment stage: implement a literature-grounded h-bn defect-family / prior contract, preserve all required baseline metrics, and run the first baseline-comparable pilot or main run on the user-provided remote 64 mpi x 2 omp lammps route.
