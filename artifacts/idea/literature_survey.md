# Idea Literature Survey

## Pass Identity

- stage: `idea`
- status: `completed`
- baseline anchor:
  - `hbn-local-poc-20260406`
  - variant `sw_bn_like_single`
- purpose:
  - confirm whether one more contract-locking child line was justified after the repaired-pilot smoke
  - lock the current route to the narrowest honest experiment object before handing off to `experiment`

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

This pass reuses the authoritative quest-level survey instead of reopening broad discovery:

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

### Narrow overlap recheck

- A targeted overlap recheck still did not surface a near-identical h-BN route that already packages this exact center-gauged categorical one-event `V_B` repaired-pilot object on the current ExTeP comparison surface.
- The closest papers remain ingredient-level anchors around defect engineering realism, experimentally active vacancy behavior, fracture sensitivity to vacancy defects, and bridge-side structural evidence.
- The resulting novelty/value verdict remains `incremental but valuable`, not mechanism-novel.

### Scientific-smoke validation

- The local scientific smoke now validates the narrowed contract directly rather than only in prepare mode.
- Durable smoke evidence shows:
  - `workflow_success = true`
  - `contract_kind = scientific_repaired_pilot`
  - `single_vacancy_mode = paired_center_gauge`
  - `event_actual_total = 1`
  - realized defect counts collapse to one categorical `V_B` event on the accepted one-event surface
- This means the earlier five-parameter wording is now no longer the best handoff surface for the main claim, even though it remains useful as an entry-path fallback preset.

## Current Frontier

### Incumbent

- `route_a_contract_locked_center_gauged_single_event_vb_continue_line`
- summary:
  - continue the ExTeP repaired-pilot line on the active child branch `idea-675c4b98`
  - keep the repaired-pilot scripts and unchanged baseline surface
  - freeze the next main run around an explicit center-gauged categorical one-event `V_B` object
  - demote five-parameter mix framing, site-policy sweep, and stronger kinetics claims to fallback, analysis, or future-branch material

### Serious alternatives

- `route_b_direct_handoff_from_idea_32fa3d35_without_one_more_child`
  - skip the final contract-locking child and move straight to experiment
- `route_c_keep_five_parameter_wording_as_the_main_claim`
  - keep the broader defect-mix wording even though the accepted one-event surface and smoke evidence both collapse the realization to one event
- `route_d_true_kinetics_or_charge_state_branch_before_next_full_pilot`
  - widen the code surface first so the next pilot can claim stronger vacancy activation realism

## Final Ranking

1. `route_a_contract_locked_center_gauged_single_event_vb_continue_line`
2. `route_b_direct_handoff_from_idea_32fa3d35_without_one_more_child`
3. `route_c_keep_five_parameter_wording_as_the_main_claim`
4. `route_d_true_kinetics_or_charge_state_branch_before_next_full_pilot`

## Why The Winner Now Dominates

- The completed `~30` paper neighborhood still supports the ExTeP repaired-pilot line as the best evidence-per-run choice.
- The latest scientific smoke confirms that the narrower center-gauged categorical `V_B` object is both executable and more honest than the older broader wording.
- This route preserves the accepted baseline contract while making the next full repaired pilot easier to interpret.

## Why The Alternatives Lost

- `route_b_direct_handoff_from_idea_32fa3d35_without_one_more_child`
  - loses because the scientific object would still remain partly implicit even though the repo already supported a cleaner child-line lock.
- `route_c_keep_five_parameter_wording_as_the_main_claim`
  - loses because the accepted one-event surface and the validated smoke both realize a single `V_B` event, so the broader wording would over-describe the actual main experiment object.
- `route_d_true_kinetics_or_charge_state_branch_before_next_full_pilot`
  - loses because it still requires a wider refactor before another comparable pilot and would overstate current code realism.

## Main Residual Risks

- The line is still incremental rather than mechanism-novel.
- The full repaired pilot may still return an ambiguous signal even though the contract is now cleaner.
- True charge-state activation and explicit migration-barrier kinetics remain future-branch material.

## Still-Open Translation Gaps

- refresh experiment control files so they describe launch, fallback, and monitoring rather than contract definition
- launch the first full repaired pilot on the validated center-gauged categorical contract
- compare fracture strength and the rest of the required metrics against both baseline and the prior mixed-valid pilot

## Recommended Next Anchor

- primary next stage: `experiment`
- immediate route:
  1. keep the validated center-gauged categorical `V_B` contract fixed
  2. sync the active worktree handoff files to the current smoke evidence
  3. launch the first full repaired pilot on the unchanged baseline surface

## Promotion Rule

- the user-requested `~30` paper neighborhood remains satisfied through the authoritative quest-level survey plus this narrow overlap recheck
- `idea-675c4b98` is the final idea-stage child for this round
- do not open another idea branch unless the full repaired pilot breaks comparability, invalidates the center-gauged categorical contract, or produces new evidence that clearly weakens the line

## Resumed Idea Pass Delta After `pilot-hbn-extep-repaired-main-002`

### Reused prior survey coverage

- the quest-level survey still provides the paper-floor coverage requested by the user, including h-BN mechanics, vacancy / impurity chemistry, grain boundaries, and PFC / XPFC bridge papers
- the current resumed pass therefore reuses that broad coverage instead of reopening another full 30-paper discovery loop

### Newly added papers or comparisons from this pass

1. `Nature 2021` - *Intrinsic toughening and stable crack propagation in hexagonal boron nitride*
   - why it matters now:
     - shows that monolayer h-BN fracture is sensitive to crack deflection, branching, and edge asymmetry rather than being a single brittle scalar
     - supports treating the remaining `fracture_strength_gpa` gap as a geometry / placement calibration problem, not immediate evidence that the whole non-vacancy family is wrong
2. `npj Computational Materials 2020` - *Stone–Wales defects in hexagonal boron nitride as ultraviolet emitters*
   - why it matters now:
     - explicitly describes h-BN Stone-Wales motifs as pentagon-heptagon defects that introduce both boron and nitrogen antisite character
     - reports that the neutral Stone-Wales defect has relatively high formation energy but can be mediated near strained or grain-boundary regions
     - supports keeping the `SW_BN_like` line alive while making the current proof-of-concept seed more placement-aware and more honest about strain context
3. resumed comparison against durable run evidence:
   - the new `SW_BN_like` run already realizes the intended family and recovers modulus / toughness behavior versus the failed `V_B` line
   - the only headline regression still open versus baseline is `fracture_strength_gpa` (`15.5577` vs `16.2767`)
   - this comparison weakens another broad defect-family branch right now and strengthens a calibration-first child line instead

### Still-missing or unresolved overlaps

- no paper in the reused or newly checked set directly calibrates the exact one-event `SW_BN_like` seed currently used in this repo on the accepted 30x30 baseline surface
- the literature still supports impurity-sensitive h-BN chemistry as important, but the repo still lacks an executable impurity-aware comparison path for the next honest main claim
- there is still no durable paper-to-code mapping that says the current minimal bond-rotation-like `SW_BN_like` seed is already fracture-faithful, so the next line should treat that as the main calibration target

### Updated frontier after the mixed-valid non-vacancy run

- incumbent:
  - `route_a_calibrated_sw_bn_like_continue_line`
  - keep the accepted baseline surface fixed, stay on ExTeP, and tighten the next child idea around fracture-aware calibration of the `SW_BN_like` seed
- serious alternatives:
  - `route_b_analysis_only_on_current_run`
    - useful if the next branch later needs support, but too diagnostic-only to serve as the main autonomous next move
  - `route_c_impurity_aware_or_charge_state_branch`
    - scientifically meaningful but not yet honest or executable in the current repo
  - `route_d_xpfc_primary_rebranch`
    - still loses on code readiness and claim defensibility

### Updated winner and why it dominates

- winner:
  - `route_a_calibrated_sw_bn_like_continue_line`
- why it wins:
  - the latest run already answered the previous family-selection question by showing that a non-vacancy `SW_BN_like` realization is executable and materially better than the failed `V_B` child line
  - the remaining weakness is narrower and more specific than a full method-family failure
  - the literature recheck supports a calibration-first explanation surface more strongly than an immediate method pivot

### Main residual risk of the winner

- if a better-calibrated `SW_BN_like` seed still cannot recover fracture strength on the unchanged comparison surface, then the quest will need either a tighter supplementary analysis package or a more radical impurity-aware branch instead of another same-family continuation
