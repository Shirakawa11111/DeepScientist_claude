# Status

Current stage: `idea -> experiment-prep` handoff for `idea-675c4b98`.

- Baseline:
  - accepted baseline remains `hbn-local-poc-20260406` (`sw_bn_like_single`)
  - the accepted metric contract is unchanged
- Measured progress:
  - the first remote ExTeP pilot completed and was recorded as `mixed_valid_pilot`
  - the run proved that the remote path and baseline comparability are trustworthy
  - the signal is mixed: modulus and toughness improved slightly, while fracture strength dropped versus baseline
  - the dedicated repaired-pilot smoke also completed end-to-end, exposed workflow-facing `fracture_strength`, and realized a single `V_B` event on the accepted one-event surface
  - the repaired-smoke trace also revealed the decisive remaining confound: single-vacancy placement still fell back to random selection because the smoke contract set `pair_event_mode` but not `single_vacancy_mode`
- Active idea:
  - continue the ExTeP line, but treat `idea-32fa3d35` only as the foundation and freeze the launch target as the contract-locked child line `idea-675c4b98`
  - the selected child line is `idea-675c4b98`: center-gauged single-event `V_B` + explicit single-vacancy center gauge + interpretability-first claim boundary on the unchanged baseline surface
  - keep the broader five-parameter mix only as smoke-validation or future-branch material
  - keep XPFC as an auxiliary bridge rather than the main line
- Current blockers:
  - the final scientific contract still needs one explicit write-through of `single_vacancy_mode=paired_center_gauge` into the repaired-pilot config path
  - the parent smoke only validated execution-path health; it did not yet validate the final center-gauged single-vacancy contract
  - the smoke, fallback, and full-run plans still need to be finalized around that narrowed center-gauged contract
- Literature state:
  - the authoritative quest-level survey already covers the user-required ~`30` directly usable papers
  - the current worktree-local cache remains only a partial mirror and should not be mistaken for the authoritative literature count
- Immediate next actions:
  - align experiment-prep documents and config touchpoints with `idea-675c4b98`
  - freeze the final `V_B` single-event contract and explicit center-gauged single-vacancy policy
  - write the smoke, fallback, and full-run plans
  - prepare one scientific repaired pilot on the unchanged metric surface
