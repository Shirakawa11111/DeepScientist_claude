# Status

Current stage: `idea -> experiment-prep` handoff for `idea-0c4a58f8`.

- Baseline:
  - accepted baseline remains `hbn-local-poc-20260406` (`sw_bn_like_single`)
  - the accepted metric contract is unchanged
- Measured progress:
  - the first remote ExTeP pilot completed and was recorded as `mixed_valid_pilot`
  - the first pilot proved that the remote path and baseline comparability are trustworthy
  - the earlier broader defect-space line still contains the strongest measured positive hint so far
  - the latest center-gauged categorical `V_B` repaired pilot completed cleanly but is worse than baseline on fracture strength, toughness, and formation-energy proxies while modulus is only flat
  - the literature survey now covers the user-required ~`30` directly usable papers and no longer supports vacancy-heavy h-BN defects as the best next mainline
  - the current code path already supports `p_as` and `p_sw_like` end-to-end on the accepted one-event typed h-BN surface
  - the extended defect config bug that had been dropping `p_sw_like` from the residual single-vacancy budget is now fixed
  - the updated local repaired-pilot smoke now completes successfully with `event_actual_total = 1` and a realized `SW_BN_like = 1` event on the accepted one-event surface
- Active idea:
  - the selected child line is `idea-0c4a58f8`: a non-vacancy-biased ExTeP alternative that keeps the unchanged one-event baseline surface but shifts the next contract toward `SW-like / antisite` emphasis and away from vacancy-dominant damage
  - keep XPFC as an auxiliary bridge rather than the main line
- Current blockers:
  - launch-facing fallback and monitoring notes still need one last cleanup around the verified `SW_BN_like` contract
  - the full remote repaired pilot has not been launched yet
  - a durable main-run execution path still needs to be opened before the paper-facing comparison can move forward
- Literature state:
  - the authoritative quest-level survey already covers the user-required ~`30` directly usable papers
  - the same survey keeps XPFC/PFC scientifically alive as a bridge, but not as the next primary line
- Immediate next actions:
  - keep the smoke-verified non-vacancy contract fixed in the repaired-pilot entrypoint
  - open the dedicated main-run execution path and launch the remote repaired pilot
  - monitor and record that main run against both baseline and the failed `V_B` branch
