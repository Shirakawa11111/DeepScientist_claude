# Idea Literature Survey

## Pass Identity

- stage: `idea`
- status: `completed`
- baseline anchor:
  - `hbn-local-poc-20260406`
  - variant `sw_bn_like_single`
- purpose:
  - test whether the current child line `idea-836a4bbe` is already the right experiment-facing contract
  - decide whether one more narrower child line is justified before experiment prep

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

### Narrow overlap recheck

- A targeted external sweep did not surface a near-identical h-BN route that already packages defect-family repair, active-vacancy caution, and the current ExTeP baseline-comparable pilot surface as one same-structure mainline.
- The closest papers remain ingredient-level anchors:
  - defect engineering and vacancy generation realism
  - experimentally active vacancy-state evidence
  - tensile or fracture sensitivity to vacancy defects
  - grain-boundary or bridge-side supporting evidence
- This means the current route still has room as a transfer-and-repair line, but the honest contribution stays incremental rather than novel in mechanism family.

### Code-realism recheck

- The current repo can already express one stable five-parameter extended defect mix:
  - total event density `rho_evt`
  - B/N split for single vacancies `beta_b`
  - pair fractions `p_vbn` and `p_as`
  - optional `p_sw_like`
- The backend also already supports site-policy and protocol controls that can stay fixed during the repaired pilot.
- However, the current code does not yet expose:
  - charge-state-aware vacancy activation
  - explicit migration-barrier or defect-kinetics fields
- Therefore the current `idea-836a4bbe` wording is still slightly too broad if it keeps implying stronger kinetics-aware defect motion than the repo can actually run today.

## Current Frontier

### Incumbent

- `route_a_extep_five_parameter_extended_defect_mix_continue_line`
- summary:
  - continue the ExTeP h-BN line on one more child branch
  - freeze the next repaired pilot around the already representable five-parameter extended defect mix
  - keep vacancy-state realism as a caution and interpretation layer, not as a falsely implemented charge-state model
  - keep kinetics as a paper-facing limitation and future branch candidate rather than overclaiming it in the executable contract

### Serious alternatives

- `route_b_keep_current_broad_repaired_pilot_line_and_move_directly_to_experiment`
  - skip another child line and treat the current `idea-836a4bbe` wording as already precise enough
- `route_c_branch_to_charge_state_or_true_kinetics_extension_before_next_pilot`
  - widen the code surface first so the next pilot can claim stronger vacancy activation or kinetics realism

## Final Ranking

1. `route_a_extep_five_parameter_extended_defect_mix_continue_line`
2. `route_b_keep_current_broad_repaired_pilot_line_and_move_directly_to_experiment`
3. `route_c_branch_to_charge_state_or_true_kinetics_extension_before_next_pilot`

## Why The Winner Now Dominates

- The completed `~30` paper neighborhood still supports the ExTeP repaired-pilot line as the best evidence-per-run choice.
- The codebase can already run the five-parameter defect-mix contract with small wiring work, so this route is concrete rather than aspirational.
- Freezing one more child line avoids overclaiming kinetics or charge-state realism that the repo cannot yet execute honestly.
- This is a better scientific handoff than pushing the current broader wording straight into experiment prep.

## Why The Alternatives Lost

- `route_b_keep_current_broad_repaired_pilot_line_and_move_directly_to_experiment`
  - loses because it leaves the experiment package carrying stronger semantics than the code currently supports
- `route_c_branch_to_charge_state_or_true_kinetics_extension_before_next_pilot`
  - loses because it would require a wider refactor before another comparable pilot, raising cost and delaying the next evidence checkpoint

## Main Residual Risks

- Vacancy activation is still only indirectly represented through species-resolved fractions rather than true charge-state modeling.
- Fracture strength and formation-energy proxies still need cleaner experiment-facing exposure if they must participate directly in automated workflow outputs.
- The current runner templates still hard-code the old single-case configuration and do not yet call the extended defect-mix builder.

## Still-Open Translation Gaps

- wire the existing extended defect-space builder into smoke and remote runner templates
- decide whether center-gauged site policy belongs in the main repaired pilot or only in a fallback
- expose `fracture_strength` cleanly enough if it must be a workflow-facing metric instead of a backend-side summary only
- collect any targeted fracture or migration-barrier papers that help interpretation, but treat them as focused follow-up rather than a blocking literature gate

## Recommended Next Anchor

- primary next stage: `idea`
- immediate route:
  1. submit one more continue-line child that freezes the five-parameter extended defect-mix contract
  2. update the paper seed so the main claim no longer overstates kinetics realism
  3. hand that new child line into `experiment` for smoke, fallback, and full-run planning

## Promotion Rule

- the user-requested `~30` paper neighborhood remains satisfied through the authoritative quest-level survey plus this narrow overlap recheck
- `idea-836a4bbe` should not be the final experiment-facing wording because it still overstates code-supported kinetics
- open one more child line now to lock the narrower executable contract
- after that child line is submitted, do not open another idea branch unless smoke validation or the next repaired pilot produces new disconfirming evidence
