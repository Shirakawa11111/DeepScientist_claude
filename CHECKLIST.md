# CHECKLIST

## Identity

- idea id: `idea-0c4a58f8`
- stage: `experiment-prep`
- next planned run id: `pending` (`repaired pilot` on the selected non-vacancy-biased one-event line is not launched yet)

## Planning

- [x] selected child idea summarized in `1-2` sentences
- [x] baseline and comparability contract confirmed
- [x] route-selection evidence and rejection reasons recorded durably
- [x] literature neighborhood recovered enough for the next lock-in decision
- [x] current child line aligned around the non-vacancy repaired-pilot question
- [x] non-vacancy one-event contract written as experiment inputs
- [ ] launch-facing smoke / fallback / monitoring notes refreshed for the repaired pilot
- [ ] full run plan written for the repaired pilot

## Implementation Prep

- [x] existing remote ExTeP execution path validated by the earlier pilot
- [x] current child idea package created and recorded durably
- [x] repaired-pilot config touchpoints enumerated
- [x] dedicated repaired-pilot runner path is already wired to `build_hbn_extended_config`
- [x] current code path already exposes `p_as` and `p_sw_like` from defect-space config into the workflow/backend
- [x] `fracture_strength` is already exposed in workflow objectives for the repaired-pilot path
- [x] selected non-vacancy contract written into the repaired-pilot config path
- [x] bounded local smoke for the non-vacancy contract completed successfully
- [ ] unrelated changes avoided or justified once any further edits begin

## Pilot / Smoke

- [x] repaired-pilot smoke command for the new contract executed
- [x] durable outputs exist under `outputs/local_smoke/`
- [x] metrics / logs are interpretable
- [x] comparability still holds
- [x] contract realized `event_actual_total = 1`
- [x] realized defect identity is verified against the intended `SW-like / antisite` bias

## Main Run

- [ ] repaired pilot launched
- [ ] monitoring cadence started
- [ ] health signals confirmed
- [ ] major runtime deviations reflected in `PLAN.md` / `plan.md`

## Validation

- [ ] repaired-pilot outputs exist
- [ ] metrics are complete on the accepted baseline surface
- [ ] fracture-strength behavior is compared against both baseline and the failed `V_B` child line
- [ ] toughness and formation proxy are compared against both baseline and the failed `V_B` child line
- [ ] main claim is classified as supported / refuted / inconclusive
- [ ] result recorded durably

## Closeout

- [ ] repaired pilot summarized in `1-2` sentences
- [ ] post-pilot route judgment recorded durably

## Immediate Blockers

- launch-facing fallback and monitoring notes still need one last cleanup around the verified `SW_BN_like` contract
- the full remote repaired pilot has not been launched yet
- a durable main-run execution path still needs to be opened before paper-facing comparison can continue
