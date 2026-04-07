# CHECKLIST

## Identity

- idea id: `idea-704d84c5`
- stage: `experiment-prep`
- next planned run id: `pilot-hbn-extep-swbnlike-context-main-001`

## Planning

- [x] selected child idea summarized in `1-2` sentences
- [x] baseline and comparability contract confirmed
- [x] latest valid-but-no-new-signal run and this-pass route decision recorded durably
- [x] literature delta for the resumed idea pass written down
- [x] the branch is explicitly narrowed to a context-conditioned `SW_BN_like` surrogate rather than a generic pristine-bulk calibration story
- [x] minimal code-change map written for local-context placement and realization logic
- [ ] smoke path and full-run path renamed around the new context-conditioned target

## Implementation Prep

- [x] existing remote ExTeP execution path already validated by the previous repaired pilots
- [x] active code touchpoints identified
- [x] baseline surface to keep fixed is explicit
- [ ] `SW_BN_like` local-context realization change list written
- [ ] placement-policy and caveat cleanup list written
- [x] no new chemistry, dataset, or metric regime drift introduced
- [ ] unrelated changes avoided or justified once edits begin

## Pilot / Smoke

- [ ] bounded smoke command updated for the context-conditioned contract
- [ ] durable outputs exist under the new smoke output path
- [ ] revised contract still realizes `event_actual_total = 1`
- [ ] realized defect identity stays on the intended `SW_BN_like` surface
- [ ] local-context controls are visible in the realized backend summary rather than only in config text
- [ ] comparability still holds on all required metrics

## Main Run

- [ ] dedicated `run/*` branch opened for `pilot-hbn-extep-swbnlike-context-main-001`
- [ ] full context-conditioned pilot launched
- [ ] monitoring cadence started
- [ ] runtime deviations reflected back into `plan.md`

Note: local smoke execution is currently blocked by missing `numpy` in this runtime; resume this step after the execution environment is restored.

## Validation

- [ ] outputs exist for the context-conditioned main run
- [ ] metrics are complete on the accepted baseline surface
- [ ] fracture strength is compared against both baseline and `run-8b37a2d2`
- [ ] modulus, toughness, and formation proxy are checked for regression
- [ ] the claim is classified as supported / mixed / refuted
- [ ] result recorded durably

## Closeout

- [ ] context-conditioned run summarized in `1-2` sentences
- [ ] post-run route judgment recorded durably

## Immediate Blockers

- the dedicated `run/*` branch for the next context-conditioned main run is not yet open
