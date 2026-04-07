# SW_BN_like Calibration Change Map

## Purpose

Translate `idea-4f0e4927` into the smallest credible code and config delta that keeps the accepted `sw_bn_like_single` comparison surface fixed while turning the current `SW_BN_like` realization into a more h-BN-specific calibrated experiment object.

## Fixed Constraints

- keep the accepted one-event surface unchanged:
  - `rho_evt = 1 / 1799`
  - `beta_b = 0.5`
  - `p_vbn = 0.0`
  - `p_as = 0.25`
  - `p_sw_like = 0.3`
- preserve `event_actual_total = 1` on smoke
- preserve a realized `SW_BN_like = 1` event rather than widening back into a family-level mix
- do not introduce new chemistry, new datasets, or a new metric regime in this round
- keep XPFC / PFC auxiliary only

## Strongest Evidence Used

- `pilot-hbn-extep-repaired-main-002` stayed comparable and improved `youngs_modulus_gpa` by about `+5.53` versus baseline, but remained below baseline on `fracture_strength_gpa` by about `-0.72`
- the realized event on the accepted surface is already `SW_BN_like = 1`, so the next bottleneck is no longer defect-family choice
- backend notes still describe the current `SW_BN_like` realization as a proof-of-concept bond-rotation-like seed rather than a calibrated h-BN defect model
- the current placement path is still pure center-gauge ranking, with no h-BN-specific fracture-path or strain-context preference beyond the existing window

## Minimal Change Map

### 1. Backend defect geometry: primary change point

- file:
  - `src/multiscale_modules/workflow/hbn_extep_backend.py`
- functions:
  - `HBNExTePBackendSettings`
  - `_apply_sw_like_rotation_pairs`
- current behavior:
  - the backend creates `SW_BN_like` by selecting a ranked B-N pair, then placing the rotated pair at `midpoint ± 0.5 * bond_length * perpendicular`
  - the current assignment is chosen by matching opposite same-species centroids, which is enough for a proof-of-concept seed but not yet a calibrated h-BN geometry model
- required minimal change:
  - add the smallest set of backend-owned calibration knobs needed for h-BN-specific `SW_BN_like` geometry if the defaults are not sufficient
  - revise `_apply_sw_like_rotation_pairs` first, not the defect-space contract
  - keep the event identity and one-event surface fixed while improving local bond-rotation geometry

### 2. Backend placement / gauge selection: secondary change point

- file:
  - `src/multiscale_modules/workflow/hbn_extep_backend.py`
- functions:
  - `_rank_center_gauge_bn_pairs`
  - `_select_ranked_single_vacancies`
  - `_apply_hbn_defects`
- current behavior:
  - placement is still governed by the existing center-gauge ranking window
  - `SW_BN_like` pairs are drawn from the same ranked B-N pair pool as the one-event placement logic
- required minimal change:
  - keep `rho_evt`, `p_as`, and `p_sw_like` unchanged
  - narrow or reinterpret pair ranking only if needed to reflect fracture-aware placement on the same accepted surface
  - treat placement calibration as a ranking-policy change, not as a new defect-family search

### 3. Contract-level site policy: smallest safe config surface

- file:
  - `experiments/main/pilot-hbn-extep-repaired-001/scripts/repaired_pilot_contract.py`
- functions / constants:
  - `DEFAULT_SITE_POLICY`
  - `build_repaired_pilot_config`
- current behavior:
  - the accepted one-event surface is already pinned here
  - placement defaults still use the inherited `paired_center_gauge` window
- required minimal change:
  - keep `SMOKE_VALIDATION_PARAMS` and `SCIENTIFIC_PILOT_PARAMS` unchanged
  - express any calibration-first placement adjustment through `DEFAULT_SITE_POLICY` or `build_repaired_pilot_config`
  - rename smoke / main-run labels and output paths around the calibration-focused contract after the change map is implemented

### 4. Specimen geometry and pristine-reference cache: optional only

- file:
  - `src/multiscale_modules/workflow/hbn_extep_backend.py`
- functions:
  - `_build_true_hbn_supercell_builder`
  - `_build_hbn_specimen`
  - `_formation_reference_cache_key`
- current behavior:
  - the current true h-BN specimen builder owns pristine orientation, crop, and edge trimming
  - pristine-reference caching ignores any future geometry-calibration knob unless the cache key is extended
- required minimal change:
  - do not touch this layer unless pair-rotation and placement calibration still leave the fracture-strength gap unexplained
  - if a geometry-builder knob is added, update `_formation_reference_cache_key` in the same patch

### 5. Explicit non-change set for this round

- keep `src/optimization/hbn_defect_space.py` unchanged because it defines the accepted comparison surface
- keep `src/multiscale_modules/workflow/hbn_pipeline.py` unchanged unless new backend or site-policy knobs need first-class validation
- do not touch the tensile input writers unless the calibration hypothesis explicitly becomes a grip / gauge-window problem rather than a defect-placement problem

## Ordered Implementation Plan

1. write contract-level placement defaults for the calibration line in `repaired_pilot_contract.py`
2. revise `_apply_sw_like_rotation_pairs` to encode the h-BN-specific geometry correction
3. adjust ranked pair selection only if the geometry fix alone is insufficient
4. update smoke naming and output paths so the next validation round is clearly separated from the previous non-vacancy family pilot
5. run one bounded smoke and confirm the accepted one-event surface still lands on `SW_BN_like = 1`
6. open the dedicated calibrated `run/*` branch only after the smoke passes

## Success Criteria

- the next smoke still realizes `event_actual_total = 1`
- the realized event remains `SW_BN_like = 1`
- the accepted baseline surface stays unchanged
- the resulting patch can be judged directly on whether it improves or honestly explains the fracture-strength gap

## Downgrade Criteria

- the revised geometry or placement policy breaks comparability on the accepted one-event surface
- the revised smoke no longer lands on a clean `SW_BN_like` event
- the calibration patch still leaves no plausible route to recover or explain fracture strength, in which case the line should downgrade toward impurity-aware chemistry or a different auxiliary bridge
