# CHECKLIST

## Identity

- idea id: `idea-4f0e4927`
- stage: `experiment-prep`
- next planned run id: `pilot-hbn-extep-swbnlike-calibrated-main-001`

## Planning

- [x] selected child idea summarized in `1-2` sentences
- [x] baseline and comparability contract confirmed
- [x] latest mixed-valid run and this-pass route decision recorded durably
- [x] literature delta for the resumed idea pass written down
- [x] the branch is explicitly narrowed to `SW_BN_like` calibration rather than a new family-level search
- [ ] minimal code-change map written for geometry / placement calibration
- [ ] smoke path and full-run path renamed around the new calibration target

## Implementation Prep

- [x] existing remote ExTeP execution path already validated by the previous repaired pilot
- [x] active code touchpoints identified
- [x] baseline surface to keep fixed is explicit
- [ ] `SW_BN_like` geometry change list written
- [ ] placement / strain-policy change list written
- [ ] no new chemistry, dataset, or metric regime drift introduced
- [ ] unrelated changes avoided or justified once edits begin

## Pilot / Smoke

- [ ] bounded local smoke command updated for the calibration-focused contract
- [ ] durable outputs exist under the new smoke output path
- [ ] revised contract still realizes `event_actual_total = 1`
- [ ] realized defect identity stays on the intended `SW_BN_like` surface
- [ ] comparability still holds on all required metrics

## Main Run

- [ ] dedicated `run/*` branch opened for `pilot-hbn-extep-swbnlike-calibrated-main-001`
- [ ] full calibrated pilot launched
- [ ] monitoring cadence started
- [ ] runtime deviations reflected back into `PLAN.md`

## Validation

- [ ] outputs exist for the calibrated main run
- [ ] metrics are complete on the accepted baseline surface
- [ ] fracture strength is compared against both baseline and `pilot-hbn-extep-repaired-main-002`
- [ ] modulus, toughness, and formation proxy are checked for regression
- [ ] the claim is classified as supported / mixed / refuted
- [ ] result recorded durably

## Closeout

- [ ] calibrated run summarized in `1-2` sentences
- [ ] post-run route judgment recorded durably

## Immediate Blockers

- the calibration-specific code-change map is not written yet
- the smoke command path still reflects the inherited non-vacancy-family branch rather than the new calibration child
- the dedicated `run/*` branch for the calibrated main run is not yet open
