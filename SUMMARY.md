# Summary

Current quest state: the accepted h-BN baseline is stable, the broader literature neighborhood is recovered, the latest center-gauged categorical `V_B` run has been closed as a clean negative result, and the active main line is now a non-vacancy ExTeP alternative that keeps XPFC auxiliary.

- What changed:
  - completed and recorded the first remote-comparable ExTeP pilot on the accepted `sw_bn_like_single` surface
  - confirmed that the remote LAMMPS path and baseline comparison contract are trustworthy
  - completed and recorded the first full center-gauged categorical `V_B` repaired pilot, which proved comparability but came back weaker than baseline on all headline metrics except essentially flat modulus
  - ruled out a vacancy-dominant child continuation as the best next mainline
  - promoted child idea `idea-0c4a58f8`, which branches away from the failed `V_B` child line and locks the next round around a non-vacancy-biased `SW-like / antisite` ExTeP contract on the unchanged one-event surface
  - kept XPFC/PFC alive only as auxiliary bridge material because the current h-BN XPFC PoC still lacks species-aware inverse mapping
- Why it matters:
  - the project is no longer blocked by route ambiguity after the negative `V_B` result
  - the next round now targets a more defensible defect family that fits both the literature and the current codebase better
  - the next experiment can reuse the same accepted metric surface and remote execution path instead of reopening the whole workflow
- Main blocker:
  - the new non-vacancy contract still needs to be written into the repaired-pilot scripts and smoke-validated
  - the one-event surface may still realize a different single defect than the nominal `SW-like / antisite` emphasis suggests, so realized defect identity must be checked before the full run
- Next recommended action:
  - write the non-vacancy-biased repaired-pilot contract into the dedicated scripts
  - run one bounded smoke to verify the realized defect identity on the unchanged baseline metric surface
  - launch one full repaired pilot on that same metric surface
