# Status

Current stage: `idea` post-result route selection on `idea-0c4a58f8`.

- Baseline:
  - accepted baseline remains `hbn-local-poc-20260406` (`sw_bn_like_single`)
  - the accepted metric contract is unchanged
- Measured progress:
  - the first full non-vacancy repaired pilot has already completed and been recorded as `mixed_valid_pilot`
  - that run stayed fully comparable and realized `event_actual_total = 1` with `SW_BN_like = 1`
  - relative to baseline, modulus improved by about `+5.53`, toughness improved slightly, formation energy returned to parity, and fracture strength remained lower by about `-0.72`
  - relative to the failed categorical `V_B` line, the new run is a real recovery rather than another clean negative result
- Current route judgment:
  - the main unresolved issue is no longer vacancy-vs-non-vacancy family choice
  - the stronger interpretation is that the current `SW_BN_like` seed is still too proof-of-concept on geometry and placement to close the fracture-strength gap cleanly
  - XPFC remains an auxiliary bridge, not the next mainline
  - impurity-aware chemistry remains scientifically relevant but still outside the current executable claim surface
- Current blockers:
  - the active branch documents still describe the old "prepare and launch" state instead of the completed mixed-valid run
  - the next child idea has not yet been submitted, so the route after this mixed-valid result is still implicit
  - the literature-to-code translation for fracture-aware `SW_BN_like` calibration is not yet captured as the next official branch
- Immediate next actions:
  - finish the resumed idea-pass literature delta
  - submit a new `continue_line` child from `run/pilot-hbn-extep-repaired-main-002`
  - hand that child branch to `experiment` with a calibration-first contract on the unchanged baseline surface
