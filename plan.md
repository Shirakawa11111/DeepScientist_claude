# PLAN

## 1. Core Contract

- quest goal: build a trustworthy h-BN migration baseline from the existing local project and case artifacts before literature-grounded route selection
- user's core requirements:
  - reuse existing repository and case runs before rebuilding
  - keep durable baseline state inside this quest root
  - preserve explicit metrics, provenance, and reasons for each decision
  - do not lock the main implementation route before the later ~30-paper review
- non-negotiable user constraints:
  - no broad rescans without a concrete decision purpose
  - avoid scattered durable outputs outside the quest
  - distinguish reusable baseline artifacts from temporary run outputs
- chosen baseline route:
  - import
- baseline id:
  - hbn-local-poc-20260406
- variant id:
  - sw_bn_like_single
- source paper:
  - not yet locked; current baseline trust relies on code, local audit notes, and existing run artifacts rather than a verified paper claim
- source repo:
  - external local git worktree `/Users/bojingkai/Desktop/20250612-2`
  - verified origin URL: `https://github.com/Shirakawa11111/Multi-scale-simulation.git`
  - user-supplied URL `https://github.com/Shirakawa11111/Multiscale-simulation-of-h-BN-migration.git` did not resolve via `git ls-remote` on 2026-04-06
- source commit / version / tag:
  - local HEAD `749d5cd4e1e1d2945035a2bfe935b4476ae3bdf6`
- task:
  - trust-rank the existing h-BN PoC smoke and closed-loop sw-like single case
  - rerun the smoke path once
  - mirror accepted provenance and metrics into this quest
- dataset / split:
  - local single-case h-BN supercell baseline
  - geometry builder `true_hbn_supercell_builder`
  - `cell_numbers = (30, 30)`
  - one `SW_BN_like` event on the `sw_bn_like_single` case
- metric contract:
  - `youngs_modulus_gpa`
  - `fracture_strength_gpa`
  - `toughness_gj_m3`
  - `formation_energy_proxy_ev`
  - `formation_energy_per_event_ev`
  - `event_actual_total`
  - atom-count / B-count / N-count before XPFC and after XPFC or minimization
  - `workflow_state`
  - `is_valid`
  - `validity_status`
- expected command path:
  - smoke verification:
    - `/Users/bojingkai/Desktop/20250612-2/.venv_hbn_local/bin/python /Users/bojingkai/Desktop/20250612-2/revision_support/hbn_06_case_runs/run_true_hbn_sw_like_single_smoke_local_20260406.py`
- expected outputs:
  - quest-local:
    - `PLAN.md`
    - `CHECKLIST.md`
    - `artifacts/reports/intake-audit-hbn-local-poc-20260406.md`
    - `baselines/imported/hbn-local-poc-20260406/attachment.yaml`
    - mirrored metric contract and verification note after smoke
  - source-side artifacts to audit and mirror:
    - `smoke_result.json`
    - `backend_summary.json`
    - `run_status.json`
    - `baseline_vs_closed_loop_comparison.csv`
- acceptance condition:
  - one smoke rerun succeeds with the current local environment
  - the existing 2026-04-06 closed-loop sw-like single artifact remains internally consistent and valid
  - provenance and accepted metrics are mirrored into quest-local baseline files
- cheapest fallback:
  - if the smoke rerun fails, keep the source artifacts as `usable_with_verification` only, switch the route to `repair`, and do not confirm the baseline gate

## 2. Execution Path

- working directory:
  - quest root for supervision
  - source code remains in the external local worktree during verification
- environment plan:
  - reuse `/Users/bojingkai/Desktop/20250612-2/.venv_hbn_local/bin/python` for the first smoke validation
  - reuse `/opt/homebrew/bin/lmp_mpi`
  - no `pyproject.toml`, `requirements.txt`, or `environment.yml` was found in the top two directory levels of the source worktree
- required downloads:
  - none for the first smoke validation
- hardware assumptions:
  - local CPU / MPI smoke only
- smoke test needed:
  - yes
- smoke command:
  - `/Users/bojingkai/Desktop/20250612-2/.venv_hbn_local/bin/python /Users/bojingkai/Desktop/20250612-2/revision_support/hbn_06_case_runs/run_true_hbn_sw_like_single_smoke_local_20260406.py`
- main validation or run command:
  - first pass: audit existing closed-loop outputs instead of rerunning the closed-loop case
  - if the smoke rerun passes and no contradiction appears, decide whether a closed-loop rerun is still worth the extra cost
- expected runtime / budget:
  - smoke: minutes-scale
  - closed-loop rerun: likely longer and only justified after smoke passes
- durable log path:
  - quest-managed `bash_exec` session logs
- verification targets:
  - smoke `workflow_success == true`
  - backend summary present
  - defect counts and objective keys present
  - closed-loop comparison row internally consistent with README and status JSON
- fastest failure signal:
  - smoke script cannot import or launch LAMMPS
  - smoke rerun writes `workflow_success = false`
  - existing closed-loop outputs disagree on state or metric surface

## 3. Risks And Revision

- main risks:
  - the accepted source is outside the quest root and currently writes outputs there
  - the environment is only locally reusable, not yet standardized via `uv`
  - the user-supplied repo URL and the local repo origin do not match
  - the current strongest closed-loop evidence is audited, not yet rerun inside this quest
- when to escalate from fast path to full audit:
  - smoke rerun fails
  - mirrored metrics disagree with the existing comparison CSV
  - the external worktree shows missing or stale source-side artifacts
- revision note:
  - current fast path trusts the external local worktree as the source of truth for code and run artifacts, but not yet as an accepted quest baseline
  - fresh smoke verification showed unusually slow scientific-library imports; the active rerun is now monitored as `slow_start_under_monitoring` rather than treated as a hard deadlock

## 4. Optional Expansion

- fallback repo or mirror:
  - current origin: `https://github.com/Shirakawa11111/Multi-scale-simulation.git`
- likely external blockers:
  - external source path changes
  - hidden environment dependency not captured by the local virtualenv
  - source-side output roots hard-coded outside the quest
- safe efficiency levers to try first:
  - rerun smoke only
  - audit existing closed-loop outputs before any heavy rerun
  - mirror only the accepted small artifacts, not the whole external tree
- health signals that justify continued monitoring rather than intervention:
  - smoke log advances through structure generation, minimize, tensile, and summary writeout
  - the output JSON files refresh without missing keys
- conditions that require plan revision or kill-and-relaunch:
  - import failure from the source worktree
  - LAMMPS launch failure
  - metric surface changes relative to the audited 2026-04-06 files
- repo summary in `1-3` bullets:
  - external local repo already contains h-BN migration audit notes and an XPFC PoC
  - the sw-like single case has both a smoke artifact and a completed closed-loop artifact
  - dependency management is implicit in a local virtualenv rather than standardized project metadata
- what the baseline actually does:
  - compares a true-hBN atomistic smoke baseline against a binary-XPFC closed-loop reconstruction on one single-defect case
- what still needs verification:
  - rerun the smoke path once now
  - create a quest-local metric contract and verification note before acceptance

## 5. Optional Code Touchpoints

| Path | Role | Why it matters now | Expected action | Notes |
|---|---|---|---|---|
| `/Users/bojingkai/Desktop/20250612-2/src/multiscale_modules/workflow/HBNSimulation.py` | h-BN XPFC workflow | proves the h-BN PoC exists | inspect | source-side only |
| `/Users/bojingkai/Desktop/20250612-2/src/multiscale_modules/workflow/hbn_extep_backend.py` | ExTeP backend bridge | confirms closed-loop entrypoint and LAMMPS dependency | inspect | source-side only |
| `/Users/bojingkai/Desktop/20250612-2/revision_support/hbn_06_case_runs/run_true_hbn_sw_like_single_smoke_local_20260406.py` | smoke command path | first rerun target | inspect | source-side only |
| `/Users/bojingkai/Desktop/20250612-2/revision_support/hbn_06_case_runs/run_true_hbn_closed_loop_sw_like_single_local_20260406.py` | closed-loop command path | current audited evidence source | inspect | rerun only if justified |

## 6. Optional Verification Plan

- required result files:
  - `smoke_result.json`
  - `backend_summary.json`
  - `run_status.json`
  - `baseline_vs_closed_loop_comparison.csv`
- required metric keys:
  - the metric contract listed above
- comparability checks:
  - same case name `sw_like_single`
  - same defect family count and geometry source
  - same cell size and h-BN bond-length metadata
- acceptance condition:
  - smoke rerun passes and the audited closed-loop outputs stay internally coherent
- downgrade / blocked condition:
  - smoke rerun fails, or the existing closed-loop artifacts are inconsistent enough that the baseline remains provisional

## 7. Checklist Link

- checklist path:
  - `CHECKLIST.md`
- which item should move next:
  - run and inspect the smoke rerun once
