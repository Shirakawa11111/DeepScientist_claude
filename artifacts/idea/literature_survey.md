# Idea Literature Survey

## Pass Identity

- stage: `idea`
- status: `completed`
- baseline anchor:
  - `hbn-local-poc-20260406`
  - variant `sw_bn_like_single`
- purpose:
  - reconcile the current child line `idea-5448dd5d` with the authoritative quest-level literature neighborhood
  - preserve a small differentiated frontier while handing the selected line forward into experiment preparation

## Active Comparison Contract

- comparison surface:
  - typed h-BN single-defect baseline case `sw_like_single`
  - geometry source `true_hbn_supercell_builder`
  - accepted defect family anchor `SW_BN_like`
  - XPFC closed-loop capability exists but is not required by the baseline contract
- primary metric:
  - `youngs_modulus_gpa`
- required comparison metrics:
  - `youngs_modulus_gpa`
  - `fracture_strength_gpa`
  - `toughness_gj_m3`
  - `formation_energy_proxy_ev`
  - `formation_energy_per_event_ev`
  - `event_actual_total`
  - typed atom-count integrity and `is_valid`
- implication:
  - the next repaired pilot must stay on the accepted mechanical, formation-proxy, and typed-species surface

## Reused Prior Survey Coverage

This pass reuses three durable evidence pools instead of reopening a broad search from scratch:

1. quest-level completed survey under `../../../artifacts/idea/literature_survey.md`
   - already covers the user-requested neighborhood of about `30` directly usable papers
   - covers h-BN mechanics, vacancy and impurity chemistry, grain boundaries, binary PFC / XPFC, and PFC-to-MD bridging
2. imported baseline contract and verification
   - `baselines/imported/hbn-local-poc-20260406/json/metric_contract.json`
   - `baselines/imported/hbn-local-poc-20260406/verification.md`
3. imported local-worktree audit / planning documents
   - `/Users/bojingkai/Desktop/20250612-2/revision_support/hbn_00_audit/hbn_migration_gap_report.md`
   - `/Users/bojingkai/Desktop/20250612-2/revision_support/hbn_03_xpfc/hbn_xpfc_migration_plan.md`

Representative reused papers from the completed quest-level survey include:

- `1705.07822` on inversion domains and grain-boundary structures in binary 2D materials
- `2112.11553` on grain rotation and coupled grain-boundary motion in binary hexagonal materials
- `2111.14289` on PFC-to-MD transfer for graphene / h-BN grain boundaries
- direct h-BN defect, vacancy, impurity, and mechanics anchors such as `2404.07166`, `2204.11671`, and `1301.2104`

## Newly Added Evidence From This Pass

### Child-line refinement carried forward

- The current incumbent is no longer a generic `semantics repair` idea.
- The selected child line is now explicitly:
  - h-BN defect taxonomy cleanup
  - vacancy-state realism instead of one-to-one vacancy assumptions
  - grain-boundary and defect-motion constraints that stay compatible with the accepted baseline surface
- XPFC / PFC remains useful as an auxiliary bridge or later ablation, not as the first main claim.

### Literature reconciliation finding

- The current worktree-local arXiv cache is only a partial mirror and contains `6` directly cached arXiv entries.
- That smaller local cache is not the authoritative literature count for this quest.
- The authoritative quest-level survey already satisfies the user's `~30` paper requirement.
- Therefore the literature gate is no longer the main blocker for `idea-5448dd5d`; the blocker has shifted to experiment-contract writing.

## Current Frontier

### Incumbent

- `route_a_extep_kinetics_constrained_defect_prior_continue_line`
- summary:
  - continue the ExTeP h-BN line on `idea-5448dd5d`
  - keep the accepted baseline contract unchanged
  - translate the literature-backed defect taxonomy, vacancy-state realism, and kinetics constraints into one repaired pilot

### Serious alternatives

- `route_b_extep_mainline_plus_xpfc_auxiliary`
  - keep ExTeP as the mainline and use XPFC only as an auxiliary generator, reconstruction prior, or follow-up ablation
- `route_c_full_binary_xpfc_primary`
  - pivot the main claim toward species-aware binary XPFC before another ExTeP-side repaired pilot

### Rejected-for-now route

- `route_d_current_single_field_xpfc_primary`
  - rejected because the current single-field graphene-derived XPFC chain remains chemistry-blind for h-BN

## Final Ranking

1. `route_a_extep_kinetics_constrained_defect_prior_continue_line`
2. `route_b_extep_mainline_plus_xpfc_auxiliary`
3. `route_c_full_binary_xpfc_primary`

## Why The Winner Still Dominates

- The completed `~30` paper neighborhood supports realistic vacancy, impurity, and grain-boundary-aware defect priors much better than the older graphene-transferred heuristic contract.
- The repo's most mature measured path is still the typed h-BN ExTeP workflow, and the first remote pilot already proved that the baseline comparison surface is trustworthy.
- The direct PFC / XPFC literature supports bridge use, structure generation, and later ablations, but still does not make the current XPFC code path the best first main experiment family.
- Opening another idea branch now would add route churn without improving the next evidence-per-run step.

## Main Residual Risks

- The defect-prior package is still only a literature-grounded design and is not yet encoded as executable repaired-pilot inputs.
- Formation energy remains a proxy surface rather than a fully trusted absolute energetics pipeline.
- h-BN defect chemistry remains impurity-sensitive, so the repaired pilot must keep chemistry-aware caveats explicit instead of assuming a clean native-defect-only space.

## Still-Open Translation Gaps

- map the recovered paper set into explicit defect-family choices, vacancy-state fractions, and kinetics constraints
- decide which impurity or contamination sensitivity belongs in the search space versus in the paper-facing limitations
- collect any targeted fracture / toughness or migration-barrier papers that are still useful for interpretation, but treat those as focused follow-up rather than a blocking literature gate

## Recommended Next Anchor

- primary next stage: `experiment`
- first experiment package:
  1. write the repaired-pilot defect-family / vacancy-state / kinetics contract
  2. enumerate the config and code touchpoints for the repaired ExTeP run
  3. write smoke, fallback, and full-run plans on the unchanged metric surface
  4. launch one repaired remote pilot before opening another route-selection round

## Promotion Rule

- the user-requested `~30` paper neighborhood is already satisfied through the authoritative quest-level survey plus this child-line refinement pass
- `idea-5448dd5d` remains the active durable idea line
- do not open another idea branch unless contract writing, smoke validation, or the next repaired pilot produces new disconfirming evidence
