# Intake Audit

## Intake Summary

- launch mode: standard
- custom profile: freeform in `quest.yaml`, but the current turn still follows the baseline-first canonical path
- user intent: recover a trustworthy h-BN baseline from existing local materials, then move to literature-grounded route selection
- recommended next anchor: baseline

## Asset Matrix

| Area | Current asset | Trust level | Why | Missing proof | Recommended action |
| --- | --- | --- | --- | --- | --- |
| Baseline | External local git worktree `/Users/bojingkai/Desktop/20250612-2` with h-BN audit notes, PoC code, and 2026-04-06 case runs | usable_with_verification | target files, case directories, and origin commit were located and inspected | one current smoke rerun plus quest-local metric import is still missing | keep as the active baseline source candidate and verify once |
| Main experiment | none recorded in this quest | missing_context | quest runtime shows no accepted idea or main run yet | no durable quest-local main experiment exists | do not treat external case runs as quest main experiments |
| Analysis | local audit documents and comparison CSVs under `revision_support/` | reference_only | they explain migration gaps and current PoC logic | not yet mirrored into quest artifacts and not yet fully cross-checked against literature | reuse as planning evidence only |
| Draft / paper | source repo contains paper files for older graphene work | reference_only | useful for provenance and rewrite scope only | not relevant to baseline acceptance | ignore for now |
| Review package | none identified for this quest | missing_context | no review packet is active here | n/a | none |
| Git / branches | external repo is a git worktree on `main` at commit `749d5cd4e1e1d2945035a2bfe935b4476ae3bdf6`, origin `https://github.com/Shirakawa11111/Multi-scale-simulation.git` | usable_with_verification | commit and origin were read successfully | full dirty-state audit was not recovered because one `git status` attempt stalled | use lightweight git identity only unless a deeper audit becomes necessary |

## Reusable Assets

- baseline:
  - `true_hbn_sw_like_single_smoke_local_20260406`
  - `true_hbn_closed_loop_sw_like_single_local_20260406`
- metrics:
  - smoke `workflow_success = true`
  - smoke objectives for modulus / strength / toughness
  - closed-loop comparison CSV for the same case
- figures:
  - `sw_like_single_overlay.png`
- draft sections:
  - none reused at this stage
- review materials:
  - none

## Conflicts / Unknowns

- conflicting baseline/result state:
  - no quest-local accepted baseline exists yet, while the strongest evidence still lives outside the quest root
- unclear provenance:
  - the user-supplied GitHub URL did not resolve via `git ls-remote`, but the local repo origin points to `Multi-scale-simulation.git`
- missing metric contract:
  - no quest-local `metric_contract.json` exists yet
- stale draft risk:
  - external paper files appear graphene-oriented and should not be treated as h-BN evidence

## Route Recommendation

- next anchor: baseline
- why now:
  - the current evidence is strong enough to avoid a blind rebuild, but still weak enough that one smoke rerun and quest-local import are needed before acceptance
- what should not be repeated:
  - broad filesystem search across the whole workspace
  - full-file rescans of large source files without a new decision purpose
- what still needs verification:
  - one smoke rerun with the current environment
  - quest-local mirroring of accepted metrics and provenance
  - a final baseline accept / block judgment
