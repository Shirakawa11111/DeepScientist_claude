# Context-conditioned SW_BN_like main run plan

- Run id: `pilot-hbn-extep-swbnlike-context-main-001`
- Parent branch: `run/run-8b37a2d2`
- Foundation idea: `idea-704d84c5`
- Baseline: `hbn-local-poc-20260406` (`sw_bn_like_single`)
- Contract status: unchanged one-event typed h-BN surface, context-conditioned `SW_BN_like` realization candidate

## Objective

Launch the first dedicated context-conditioned main run after the calibrated no-new-signal rerun on `run-8b37a2d2`, using the same accepted `rho_evt=1/1799`, `beta_b=0.5`, `p_vbn=0.0`, `p_as=0.25`, `p_sw_like=0.3` surface with backend placement/geometry cleanup focused on local-context control.

## Planned execution

1. Local smoke check
   - `python experiments/main/pilot-hbn-extep-repaired-001/scripts/run_true_hbn_repaired_smoke_local.py`
   - Verify `event_actual_total = 1`, `SW_BN_like = 1`, no metric drift on required metrics relative to earlier smoke path.

2. Remote smoke for identical contract
   - `python experiments/main/pilot-hbn-extep-repaired-001/scripts/run_hbn_repaired_remote.py --mode smoke`
   - Check `driver_summary.json` and `backend_summary.json` for event identity and placement diagnostics.

3. Full remote main
   - `python experiments/main/pilot-hbn-extep-repaired-001/scripts/run_hbn_repaired_remote.py --mode main`
   - Compare against both baseline and `run-8b37a2d2` for: `fracture_strength_gpa`, `youngs_modulus_gpa`, `toughness_gj_m3`, `formation_energy_proxy_ev`, `formation_energy_per_event_ev`, `event_actual_total`.

## Acceptance criteria

- Maintains accepted baseline contract and comparability.
- Keeps `event_actual_total = 1` and intended `SW_BN_like` realization.
- Improves or clarifies fracture-strength gap on unchanged surface.
- Records results in an experiment-specific `RESULT.json` under this run directory.

## Failure handling

If execution exits with non-comparable outcomes or the intended event identity, downgrade to analysis-campaign route and return to decision stage.
