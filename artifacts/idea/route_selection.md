# Route Selection

## Stage Objective

Choose the next durable research line after baseline confirmation, using the accepted h-BN metric contract, current repo reality, and an expanded literature neighborhood of about `30` relevant papers.

## Strongest Evidence Used

- accepted baseline contract in `baselines/imported/hbn-local-poc-20260406/json/metric_contract.json`
- baseline verification record proving the typed h-BN LAMMPS route is trustworthy
- local migration audit showing the graphene-to-h-BN break is chemistry-aware defect semantics and species-aware reconstruction
- local XPFC migration audit showing the current `n + eta` bridge is useful but still auxiliary
- expanded survey in `artifacts/idea/literature_survey.md`

## Constraints And Comparability

- keep the accepted baseline comparison surface unchanged
- do not introduce a new dataset or a new evaluation regime
- do not promote a route that depends on pretending the current XPFC PoC is already chemistry-complete
- prefer the route with the best evidence-per-run on the user-provided remote LAMMPS server

## Candidate Routes

1. `route_a_extep_defect_space_mainline`
   - Use the typed h-BN ExTeP workflow as the main experiment family and redesign defect-space priors from the h-BN literature.
2. `route_b_extep_mainline_plus_xpfc_auxiliary`
   - Keep ExTeP as the mainline and use XPFC only as an auxiliary generator, ablation, or reconstruction prior.
3. `route_c_full_binary_xpfc_primary`
   - Make binary XPFC the primary line and rebuild the main claim around species-aware continuum modeling first.

## Selection Criteria

- claim defensibility
- code readiness
- compatibility with the accepted metric contract
- expected evidence-per-run
- paper-facing risk

## Winner

- selected route: `route_a_extep_defect_space_mainline`

## Why It Won

- It is the only route that already matches the trusted typed h-BN execution path in the repo.
- The expanded literature supports realistic h-BN defect priors, grain-boundary effects, vacancy energetics, and impurity sensitivity strongly enough to justify a defect-space mainline now.
- The direct PFC / XPFC literature supports XPFC as a bridge or supplementary generator, not yet as the strongest primary claim for the first main experiment.

## Why The Alternatives Lost

- `route_b_extep_mainline_plus_xpfc_auxiliary`
  - strong second-best route, but it is better framed as an auxiliary package after the mainline is stable rather than as the first promoted line
- `route_c_full_binary_xpfc_primary`
  - scientifically interesting, but the current code and evidence burden make it too expensive and too risky as the first mainline

## Main Residual Risk

- The ExTeP-side h-BN defect semantics still need one careful cleanup and literature-calibrated redesign before the first main experiment can support a strong paper claim.

## Success Criteria For The Next Stage

- implement a literature-grounded h-BN defect-family / prior contract
- preserve all required baseline metrics
- produce the first baseline-comparable pilot or main experiment on the remote LAMMPS route

## Downgrade Or Abandonment Criteria

- if the defect-family redesign still collapses into graphene-style heuristics
- if typed-species integrity or required metrics cannot be preserved
- if the first pilot shows the current ExTeP path cannot support a trustworthy h-BN defect search

## Recommended Next Anchor

- `experiment`
