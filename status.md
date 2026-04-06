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
- Active idea:
  - the selected child line is `idea-0c4a58f8`: a non-vacancy-biased ExTeP alternative that keeps the unchanged one-event baseline surface but shifts the next contract toward `SW-like / antisite` emphasis and away from vacancy-dominant damage
  - keep XPFC as an auxiliary bridge rather than the main line
- Current blockers:
  - the repaired-pilot contract still needs to be rewritten around the selected non-vacancy route
  - the new contract has not yet been smoke-validated, so the realized single defect identity is still unverified
  - the smoke, fallback, and full-run plans still need to be finalized around that narrowed non-vacancy contract
- Literature state:
  - the authoritative quest-level survey already covers the user-required ~`30` directly usable papers
  - the same survey keeps XPFC/PFC scientifically alive as a bridge, but not as the next primary line
- Immediate next actions:
  - align experiment-prep documents and config touchpoints with `idea-0c4a58f8`
  - write the non-vacancy-biased one-event repaired-pilot contract into the dedicated scripts
  - run one bounded smoke to verify realized defect identity on the unchanged metric surface
  - prepare one scientific repaired pilot on that unchanged metric surface
