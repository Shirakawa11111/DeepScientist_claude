# Idea Literature Survey

## Pass Identity

- stage: `idea`
- status: `completed`
- baseline anchor:
  - `hbn-local-poc-20260406`
  - variant `sw_bn_like_single`
- active line under review:
  - `idea-32fa3d35`
- purpose:
  - decide whether `idea-32fa3d35` is already the final experiment-facing contract
  - decide whether one more narrower child line is justified before experiment prep

## Active Comparison Contract

- comparison surface:
  - typed h-BN single-defect baseline case `sw_like_single`
  - geometry source `true_hbn_supercell_builder`
  - accepted one-event defect surface
  - ExTeP repaired-pilot execution path stays primary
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
  - the next repaired pilot must remain on the accepted one-event mechanical and formation-proxy surface
  - no new dataset, no widened multi-event regime, and no XPFC-primary pivot are justified for the next main run

## Reused Prior Survey Coverage

This pass reuses the already completed quest-level paper neighborhood instead of reopening a broad search.

1. authoritative prior scout and idea passes
   - the quest already recovered about `30` directly usable papers across h-BN mechanics, vacancy and impurity chemistry, grain boundaries, binary PFC / XPFC, and PFC-to-MD bridging
2. durable paper and knowledge memory from the latest narrowing rounds
   - `memory/papers/post-pilot-h-bn-defect-prior-survey-delta-for-the-refined-extep-child-line.md`
   - `memory/knowledge/why-xpfc-remains-auxiliary-after-the-post-pilot-scout-delta.md`
   - `memory/knowledge/h-bn-defect-prior-realism-after-post-pilot-scout-pass.md`
3. accepted baseline contract and verification
   - `baselines/imported/hbn-local-poc-20260406/json/metric_contract.json`
   - `baselines/imported/hbn-local-poc-20260406/verification.md`

Representative reused anchors remain:

- `1705.07822` on inversion domains and grain-boundary structures in binary 2D materials
- `2112.11553` on grain rotation and coupled grain-boundary motion in binary hexagonal materials
- `2111.14289` on PFC-to-MD transfer for graphene / h-BN grain boundaries
- direct h-BN defect and mechanics anchors such as `2404.07166`, `2204.11671`, and `1301.2104`

## Newly Added Evidence From This Pass

### Contract-level code recheck

- The backend already supports explicit single-vacancy center-gauged placement.
- In `src/multiscale_modules/workflow/hbn_extep_backend.py`, ranked center-gauge selection is only applied to single vacancies when `single_vacancy_mode=paired_center_gauge` is written through explicitly.
- The current repaired-pilot contract path and validated smoke output still set only `pair_event_mode=paired_center_gauge`.
- Therefore the remaining gap is not missing capability; it is that the scientific contract and execution preset are still not fully aligned.

### Paper-seed recheck

- `outline-004` already captures the categorical one-event `V_B` story under the unchanged baseline contract.
- However, its current framing still treats site-policy sensitivity as a main-text follow-up question rather than making the center-gauged single-vacancy choice part of the main experiment object.
- For the next main run, it is cleaner to lock center-gauged placement into the main contract first and leave any residual site-policy sweep as later supplementary analysis.

### Narrow overlap and value recheck

- No near-identical route surfaced that already packages all of the following as one same-structure next step:
  - an h-BN ExTeP repaired pilot
  - an unchanged one-event baseline-comparison surface
  - an explicitly center-gauged categorical `V_B` contract
  - an interpretability-first claim boundary that avoids overclaiming true kinetics
- The honest value of the route therefore remains:
  - transfer-and-repair value
  - cleaner causal isolation of defect identity vs placement
  - infrastructure value for later analysis and paper writing
- The route does not become mechanism-novel; it remains incremental but defensible.

## Current Frontier

### Incumbent

- `route_a_contract_locked_center_gauged_vb_continue_line`
- summary:
  - continue the ExTeP h-BN line on one more child branch
  - freeze the next repaired pilot around a center-gauged categorical one-event `V_B` contract on the unchanged baseline surface
  - state explicitly that the main claim is interpretability-first rather than a stronger kinetics or charge-state realism claim
  - treat site-policy sweep, five-parameter mix, and true-kinetics extensions as later analysis or future branches

### Serious alternatives

- `route_b_keep_idea_32fa3d35_and_move_directly_to_experiment`
  - treat the current active child line as already precise enough and skip another idea promotion
- `route_c_branch_to_site_policy_sweep_or_true_kinetics_before_main_pilot`
  - spend the next round on broader site-policy exploration or stronger kinetics realism before a clean main repaired pilot exists

## Final Ranking

1. `route_a_contract_locked_center_gauged_vb_continue_line`
2. `route_b_keep_idea_32fa3d35_and_move_directly_to_experiment`
3. `route_c_branch_to_site_policy_sweep_or_true_kinetics_before_main_pilot`

## Why The Winner Now Dominates

- The current active line already identified the right confound, but it still frames the last step mainly as a config repair.
- A final contract-lock child line is cheap because the required backend capability already exists; it buys a cleaner experiment object without widening the baseline contract.
- This extra narrowing also aligns idea wording, experiment handoff, and paper seed around the same claim boundary: a center-gauged categorical `V_B` repaired pilot, not a broader defect-mix or quasi-kinetics story.
- The next main run should be the first interpretable repaired pilot, not an analysis-first detour.

## Why The Alternatives Lost

- `route_b_keep_idea_32fa3d35_and_move_directly_to_experiment`
  - loses because it still leaves an avoidable ambiguity between a config-level fix and the actual scientific object of the next run
  - it would carry that ambiguity into both experiment planning and later paper framing
- `route_c_branch_to_site_policy_sweep_or_true_kinetics_before_main_pilot`
  - loses because it spends the next round on secondary uncertainty before the quest has one clean repaired-pilot result on the narrowed contract
  - it also raises cost and scope without improving immediate baseline comparability

## Main Residual Risks

- The route remains incremental rather than mechanism-novel.
- True charge-state activation and explicit migration-barrier kinetics are still absent and must stay in limitations or future branches.
- If the center-gauged main run still proves highly placement-sensitive, a follow-up analysis campaign will be required.

## Still-Missing Or Unresolved Overlaps

- A focused later read on fracture-specific h-BN failure papers may still help interpretation, but it is no longer a blocking idea gate.
- A later bridge-specific paper pass may still help XPFC/PFC follow-up framing, but XPFC remains auxiliary for the current mainline.
- No blocking literature overlap remains for promoting one more narrower ExTeP child line now.

## Recommended Next Anchor

- primary next stage: `idea`
- immediate route:
  1. submit one more continue-line child that locks the main experiment object as a center-gauged categorical one-event `V_B` repaired pilot
  2. refresh the paper seed so the main-text question follows that locked contract
  3. hand the new child line into `experiment` for smoke, fallback, and full-run planning

## Promotion Rule

- the user-requested `~30` paper neighborhood remains satisfied through the authoritative earlier survey plus this narrower contract-level recheck
- `idea-32fa3d35` is strong enough to dominate the frontier, but one final child line is still justified because it converts a config-level fix into a paper-defensible experiment object
- after that child line is submitted, do not open another idea branch unless the next smoke or main repaired pilot produces new disconfirming evidence
