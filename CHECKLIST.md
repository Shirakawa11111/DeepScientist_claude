# CHECKLIST

## Identity

- idea id: `idea-32fa3d35`
- stage: `experiment-prep`
- next planned run id: `pending` (`repaired pilot` on the center-gauged categorical one-event V_B line is not launched yet)

## Planning

- [x] selected child idea summarized in `1-2` sentences
- [x] baseline and comparability contract confirmed
- [x] route-selection evidence and rejection reasons recorded durably
- [x] literature neighborhood recovered enough for the next lock-in decision
- [x] current child line and paper seed aligned around the repaired-pilot question
- [ ] categorical one-event `V_B` contract with explicit `single_vacancy_mode=paired_center_gauge` written as experiment inputs
- [x] smoke-validation preset is separated from the final scientific repaired-pilot contract on the single-event surface
- [x] the single-vacancy site-policy confound is identified and recorded durably
- [ ] final center-gauged single-vacancy site-policy decision written into the repaired-pilot config path
- [ ] smoke plan written for the repaired pilot
- [ ] full run plan written for the repaired pilot
- [ ] fallback options written for the repaired pilot

## Implementation Prep

- [x] existing remote ExTeP execution path validated by the earlier pilot
- [x] current child idea package created and recorded durably
- [x] repaired-pilot config touchpoints enumerated
- [x] dedicated repaired-pilot runner path wired to `build_hbn_extended_config`
- [x] `fracture_strength` exposed in workflow objectives for the repaired-pilot path
- [ ] explicit `single_vacancy_mode=paired_center_gauge` write-through added to the repaired-pilot contract path
- [ ] unrelated changes avoided or justified once edits begin

## Pilot / Smoke

- [x] repaired-pilot smoke command executed
- [x] outputs look valid
- [x] metrics / logs are interpretable
- [x] comparability still holds

## Main Run

- [ ] repaired pilot launched
- [ ] monitoring cadence started
- [ ] health signals confirmed
- [ ] major runtime deviations reflected in `PLAN.md` / `plan.md`

## Validation

- [ ] repaired-pilot outputs exist
- [ ] metrics are complete on the accepted baseline surface
- [ ] fracture-strength behavior is compared against both baseline and the prior mixed pilot
- [ ] main claim is classified as supported / refuted / inconclusive
- [ ] result recorded durably

## Closeout

- [ ] repaired pilot summarized in `1-2` sentences
- [ ] post-pilot route judgment recorded durably

## Immediate Blockers

- the smoke-validation preset proved the new entrypoint works, but it also proved the single-event surface collapses the nominal mix into one realized event (`V_B` in the validated smoke)
- the current smoke contract still leaves single-vacancy placement unfrozen because it sets `pair_event_mode` but not `single_vacancy_mode`
- the final scientific `V_B` repaired-pilot contract still needs one explicit center-gauged single-vacancy narrowing step before a full run
- smoke, fallback, and full-run plans still need to be rewritten around that center-gauged categorical contract
