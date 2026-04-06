---
id: idea-5448dd5d-draft
type: ideas
kind: idea_draft
title: Kinetics-constrained ExTeP h-BN defect-prior continue line with PFC/XPFC kept
  auxiliary Draft
idea_id: idea-5448dd5d
quest_id: '002'
scope: quest
branch: idea/002-idea-5448dd5d
worktree_root: /Users/bojingkai/Desktop/Oxford/DeepScientist/quests/002/.ds/worktrees/idea-idea-5448dd5d
next_target: extend the paper neighborhood toward the user-required ~30 papers while
  finalizing the kinetics-constrained defect-prior contract, then update plan/checklist
  and launch one repaired pilot on the unchanged baseline surface.
method_brief: 'Continue the ExTeP line as a more concrete child round: encode an h-BN-specific
  defect taxonomy, avoid one-to-one vacancy-state assumptions, add kinetics-aware
  motion constraints, preserve the accepted sw_bn_like_single metric contract, and
  run one repaired pilot before any deeper implementation lock-in. PFC/XPFC stays
  as auxiliary bridge material rather than the primary research object.'
selection_scores:
  quality_gate: '{''novelty'': 1, ''falsifiability'': 2, ''feasibility'': 2, ''evidence_quality'':
    2, ''constraint_fit'': 2, ''total'': 9}'
  novelty_label: incremental_but_valuable
  claim_defensibility: 5
  code_readiness: 5
  metric_contract_fit: 5
  evidence_per_run: 5
  literature_gate_alignment: 5
  xpfc_primary_readiness: 2
mechanism_family: extep_hbn_kinetics_constrained_defect_prior_mainline
change_layer: method
source_lens: post_scout_kinetics_taxonomy_refinement
foundation_ref:
  kind: idea
  ref: idea-ea0c4628
  branch: idea/002-idea-ea0c4628
  worktree_root: /Users/bojingkai/Desktop/Oxford/DeepScientist/quests/002/.ds/worktrees/idea-idea-ea0c4628
  idea_id: idea-ea0c4628
  label: Idea `idea-ea0c4628` on `idea/002-idea-ea0c4628`
foundation_reason: null
lineage_intent: continue_line
created_at: '2026-04-06T21:00:25+00:00'
updated_at: '2026-04-06T21:00:25+00:00'
tags:
- branch:idea/002-idea-5448dd5d
- idea-draft
- lineage:continue_line
---
# Kinetics-constrained ExTeP h-BN defect-prior continue line with PFC/XPFC kept auxiliary

## Motivation (SCQA)

- Situation: the accepted `sw_bn_like_single` baseline is stable, and the first remote ExTeP pilot is already trustworthy on the same comparison surface.
- Complication: that pilot is only `mixed_valid_pilot`, and the strongest remaining confounder is not execution readiness but graphene-transferred defect semantics.
- Question: can a literature-grounded h-BN defect taxonomy, vacancy-state realism, and grain-boundary kinetic contract rescue the ExTeP line enough to justify deeper implementation?
- Answer: promote a repaired ExTeP child line that tests those constraints directly before any XPFC-primary pivot or large implementation lock-in.

## Reasoning

- Main hypothesis: the mixed pilot is driven primarily by unrealistic defect-family and prior assumptions rather than by failure of the ExTeP mechanism family itself.
- Competing hypothesis 1: the mixed pilot is mostly protocol noise, so semantics repair will not materially improve fracture-strength behavior.
- Competing hypothesis 2: the cleaner long-term story is actually a PFC/XPFC bridge, so ExTeP should become secondary instead of primary.
- Evidence pointer 1: vacancy defects reduce tensile strength and strain in h-BN MD, so vacancy-heavy priors should not be treated as mechanically neutral.
- Evidence pointer 2: ion-beam defect-engineering papers show that h-BN defect outcomes depend on process, substrate interaction, and edge/amorphization pathways rather than one generic vacancy bucket.
- Evidence pointer 3: a recent defect-dynamics MLIP gives a first-step grain-boundary activation barrier around `2.2 eV` and later easier motion around `0.42 eV`, which argues against freely mobile defect motion assumptions.
- Evidence pointer 4: h-BN and heterostructure PFC-to-MD papers keep the bridge route alive, but still as auxiliary support rather than the best immediate primary claim.

## Falsifiable Claim

Under the unchanged `sw_bn_like_single` boundary, replacing heuristic graphene-style defect priors with an h-BN-specific defect taxonomy, vacancy-state caution, and kinetics-aware motion constraints should improve `fracture_strength_gpa` versus the current mixed pilot while keeping `youngs_modulus_gpa` and `toughness_gj_m3` non-regressive on the same accepted metric surface.

## Why Now

The first pilot already removed the infrastructure uncertainty. The latest literature delta no longer just says “repair semantics”; it says *what* must be repaired next: defect taxonomy, vacancy-state realism, and kinetics. That makes the next round specific enough to promote as a new child line instead of leaving it as a vague note.

## Theory And Method

Keep the typed h-BN ExTeP workflow as the main engine, but redesign the defect prior contract around three layers:

1. defect taxonomy: distinguish boron vacancies, richer irradiation-linked defect outcomes, and defected-edge / amorphized pathways instead of one generic vacancy bucket.
2. vacancy-state realism: do not equate created vacancy counts with experimentally relevant active charged subsets; treat that mapping as partial and state-dependent.
3. kinetics-aware motion: treat at least some grain-boundary or defect motions as kinetically constrained rather than freely mobile.

PFC/XPFC remains in the route as an auxiliary generator / reconstruction / boundary-analysis family, supported by h-BN and heterostructure bridge papers, but not as the main immediate claim.

## Code-Level Plan

- tighten the defect-family / prior contract in the h-BN defect-space search layer.
- thread the repaired prior semantics into the ExTeP workflow/backend configuration path that generates and perturbs typed h-BN specimens.
- preserve the accepted metric contract and species-integrity checks exactly as in the current pilot.
- prepare one repaired pilot first; only then consider ablations on defect taxonomy, vacancy-state mapping, or auxiliary PFC/XPFC bridge usage.

## Minimal Experiment

Run one repaired ExTeP pilot on the same remote-comparable `sw_bn_like_single` surface, compare it against both the accepted baseline and the current mixed pilot, and inspect whether fracture-strength behavior improves without losing species integrity or collapsing the modulus/toughness surface.

## Abandon Condition

Abandon or downgrade this line if the repaired pilot still requires graphene-style heuristics, still fails to preserve the accepted comparison surface, or shows no meaningful recovery in `fracture_strength_gpa` while remaining no more interpretable than the current mixed pilot.

## Strongest Alternative Hypothesis

The current mixed pilot may be dominated by protocol or robustness noise rather than defect-prior semantics, in which case a robustness-focused ExTeP line or a later XPFC/PFC bridge line would become the better next route.

## Relation To Literature

This route is **incremental but valuable**, not a clean novelty claim. The literature already supports binary PFC/XPFC foundations and even h-BN PFC-to-MD bridge work, so the contribution is not “invent PFC for h-BN.” The value is narrower and more defensible: use that literature to prevent an overconfident ExTeP claim, sharpen the defect prior contract, and test whether a repaired ExTeP line still deserves deeper investment under the accepted quest comparison surface.

## References

1. Ratul Paul, Tamanna Tasnim, Rajkumar Dhar, Satyajit Mojumder, Sourav Saha, and Mohammad Abdul Motalab. "Study of Uniaxial Tensile Properties of Hexagonal Boron Nitride Nanoribbons." arXiv:1710.05790, 2017.
2. Evgenii Glushkov, Michal Macha, Esther Rath, Vytautas Navikas, Nathan Ronceray, Cheol Yeon Cheon, Ahmed Aqeel, Ahmet Avsar, Kenji Watanabe, Takashi Taniguchi, Ivan Shorubalko, Andras Kis, Georg Fantner, and Aleksandra Radenovic. "Engineering optically active defects in hexagonal boron nitride using focused ion beam and water." arXiv:2107.02254, 2021.
3. Amedeo Carbone, Ilia D. Breev, Johannes Figueiredo, Silvan Kretschmer, Leonard Geilen, Amine Ben Mhenni, Johannes Arceri, Arkady V. Krasheninnikov, Martijn Wubs, Alexander W. Holleitner, Alexander Huck, Christoph Kastl, and Nicolas Stenger. "Quantifying the creation of negatively charged boron vacancies in He-ion irradiated hexagonal boron nitride." arXiv:2501.18481, 2025.
4. John Janisch, Duy Le, and Talat S. Rahman. "Machine learned potential for defected single layer hexagonal boron nitride." arXiv:2512.11206, 2025.
5. Haikuan Dong, Petri Hirvonen, Zheyong Fan, and Tapio Ala-Nissila. "Heat transport in pristine and polycrystalline single-layer hexagonal boron nitride." arXiv:1806.07936, 2018.
6. Petri Hirvonen, Vili Heinonen, Haikuan Dong, Zheyong Fan, Ken R. Elder, and Tapio Ala-Nissila. "Phase field crystal model for heterostructures." arXiv:1908.05564, 2019.
7. Zhi-Feng Huang, K. R. Elder, and Nikolas Provatas. "Phase field crystal dynamics for binary systems: Derivation from dynamical density functional theory, amplitude equation formalism, and applications to alloy heterostructures." arXiv:1006.1332, 2010.
