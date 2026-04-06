# Active User Requirements

- updated_at: 2026-04-06T16:36:32+00:00
- quest_id: 002

## Long-Term Goal

Multiscale-simulation-of-h-BN-migration

## Working Rule

Treat the requirements in this file as higher priority than stale background plans.

## Latest Added Requirement

- source: web-react
- created_at: 2026-04-06T16:36:32+00:00

Project Bootstrap

Project title: Multiscale-simulation-of-h-BN-migration
Project id: 002
User language: Chinese

Primary Research Request
Build a trustworthy baseline for the h-BN migration multiscale simulation project from the existing repository and local materials, then perform a literature-grounded route selection before committing to large-scale implementation. The project should first read about 30 relevant papers, audit and reuse the current code and case artifacts, and then decide whether the present direction is worth deeper implementation or whether a revised route is more justified.

Research Goals

Produce a trustworthy baseline
Decide whether the current direction is worth implementation
Preserve clean artifacts, metrics, and reasons for each decision

Baseline Context
A partial baseline already exists in the current repository and local project paths. The first obligation is to discover, repair, consolidate, and validate a reusable baseline from those existing materials before rebuilding anything major from scratch.

Reference Papers / Repositories / Local Paths

GitHub repository: [https://github.com/Shirakawa11111/Multiscale-simulation-of-h-BN-migration.git](https://github.com/Shirakawa11111/Multiscale-simulation-of-h-BN-migration.git)
src/multiscale_modules/workflow/hbn_extep_backend.py
src/multiscale_modules/workflow/HBNSimulation.py
src/multiscale_modules/xpfc/HBNXPFCModel_POC.py
src/optimization/hbn_defect_space.py
src/lammps_scripts/BN.extep
revision_support/hbn_00_audit/hbn_migration_gap_report.md
revision_support/hbn_03_xpfc/hbn_xpfc_migration_plan.md
revision_support/hbn_06_case_runs
revision_support/hbn_06_case_runs/true_hbn_sw_like_single_smoke_local_20260406
revision_support/hbn_06_case_runs/true_hbn_closed_loop_sw_like_single_local_20260406

Operational Constraints

Read about 30 relevant papers before locking the main implementation route.
Do not repeatedly read invalid, irrelevant, or oversized files without a clear decision purpose.
Prefer targeted inspection, summaries, diffs, and selective reads over brute-force full-file rescans.
Clean temporary caches, disposable intermediates, and bulky generated artifacts in a timely way.
Keep all durable outputs inside the project root.
Avoid scattered data handling; relevant inputs, runs, reports, and derived artifacts should be consolidated into a controlled directory structure under the project root, or managed through an equally strict centralized indexing or mapping scheme.
Maintain a clear distinction between raw inputs, reusable baseline artifacts, processed intermediates, experiment outputs, temporary caches, and final deliverables.
Reuse existing case runs, reports, scripts, and baseline artifacts whenever possible before rebuilding.
Habitually synchronize meaningful progress to the corresponding private GitHub repository using controlled branches and meaningful commits.
Do not assume that the only valid route is direct multiscale coupling from atomistic to continuum scales; also consider a route in which defects are constructed in PFC or XPFC and then converted toward molecular dynamics through peak-based atomistic reconstruction or an equivalent mapping.
Control token usage, disk clutter, and experimental sprawl as real project costs.

Research Delivery Mode

A research paper is required for this project.
The project should normally continue through baseline, literature-grounded idea selection, implementation, main experiments, necessary analysis, paper outline, drafting, revision, and paper bundle preparation.
Do not stop after obtaining only one improved algorithm or one promising run.
After each `artifact.record_main_experiment(...)`, first interpret the measured result, then decide whether to improve further, run necessary follow-up analysis, or move into writing.
The idea stage only creates or revises a candidate direction; the round is not complete until a main experiment result is recorded and routed.
Unless the user explicitly changes scope, do not terminate the project before at least one paper-like deliverable exists.

Decision Handling Mode

Autonomous decision mode is active.
Do not hand ordinary route, branch, cost, baseline-reuse, or experiment-selection decisions back to the user.
Report chosen routes through threaded progress or milestone updates, and keep moving unless you are explicitly requesting final completion approval.

Launch Mode

Standard launch mode is active.
Standard profile: canonical research workflow.
Start from the canonical research graph unless durable state later proves that a non-standard entry path is better.

Research Contract

Launch mode: Standard mode: start from the ordinary canonical research loop and let the default stage graph drive the first round.
Standard entry type: Canonical research workflow: follow the ordinary research graph from baseline and idea selection through experiment, analysis, and paper work when justified.
Research intensity: Balanced: secure a trustworthy baseline and probe one justified direction without overcommitting.
Decision policy: Autonomous: decide ordinary route choices yourself, keep the user informed through threaded updates, and do not hand routine decisions back to the user.
Research paper required: Yes
Scope: Baseline + direction: secure the baseline, then test one promising improvement direction.
Baseline policy: Restore from URL: recover the baseline from provided repositories or artifact links.
Review follow-up policy: Not applicable outside the Review custom task type.
Baseline execution policy: Standard baseline handling from the ordinary research loop.
Manuscript edit mode: No manuscript-facing custom edit contract requested.
Resource policy: Balanced: keep progress steady while still controlling cost and risk.
Git strategy: Semantic head + controlled integration: keep a cleaner main line and merge only reviewed branches.
Time budget per research round: 24 hour(s)

Mandatory Working Rules

Keep all durable files inside the project root.
Reuse existing baseline artifacts whenever possible before rebuilding them.
Standard launch mode is active here: use the canonical research graph unless later durable evidence justifies a different entry path.
Emit explicit milestone updates after each meaningful step.
Every decision must include reasons, evidence, and the next recommended action.
If the startup contract already fixes the delivery mode and baseline policy, follow it without asking the user again unless cost, safety, or scope changes materially.
If manuscript edits are required, make the section-level deltas explicit and keep the replacement wording copy-ready.
Autonomous mode is the default contract here: decide the route yourself and continue unless you are requesting explicit completion approval.
Inspect the GitHub repository state and reconcile it with the local paths and revision_support artifacts before proposing major new implementation work.
Normalize the file layout before substantial processing by consolidating relevant materials into a controlled project-root structure or registering them through a single controlled indexing layer.
Do not allow experiment outputs, temporary notebooks, copied scripts, or ad hoc analysis files to accumulate in scattered locations.
Every durable artifact must have a stable home, a clear purpose, and a reproducible relation to its source inputs.
Temporary files, caches, and disposable intermediates must be easy to identify and safe to clean.
Before committing to the main implementation route, complete the planned literature review of about 30 relevant papers and produce a structured route-selection rationale.

## Active Requirement History

1. [web-react] [2026-04-06T16:36:32+00:00] Project Bootstrap

Project title: Multiscale-simulation-of-h-BN-migration
Project id: 002
User language: Chinese

Primary Research Request
Build a trustworthy baseline for the h-BN migration multiscale simulation project from the existing repository and local materials, then perform a literature-grounded route selection before committing to large-scale implementation. The project should first read about 30 relevant papers, audit and reuse the current code and case artifacts, and then decide whether the present direction is worth deeper implementation or whether a revised route is more justified.

Research Goals

Produce a trustworthy baseline
Decide whether the current direction is worth implementation
Preserve clean artifacts, metrics, and reasons for each decision

Baseline Context
A partial baseline already exists in the current repository and local project paths. The first obligation is to discover, repair, consolidate, and validate a reusable baseline from those existing materials before rebuilding anything major from scratch.

Reference Papers / Repositories / Local Paths

GitHub repository: [https://github.com/Shirakawa11111/Multiscale-simulation-of-h-BN-migration.git](https://github.com/Shirakawa11111/Multiscale-simulation-of-h-BN-migration.git)
src/multiscale_modules/workflow/hbn_extep_backend.py
src/multiscale_modules/workflow/HBNSimulation.py
src/multiscale_modules/xpfc/HBNXPFCModel_POC.py
src/optimization/hbn_defect_space.py
src/lammps_scripts/BN.extep
revision_support/hbn_00_audit/hbn_migration_gap_report.md
revision_support/hbn_03_xpfc/hbn_xpfc_migration_plan.md
revision_support/hbn_06_case_runs
revision_support/hbn_06_case_runs/true_hbn_sw_like_single_smoke_local_20260406
revision_support/hbn_06_case_runs/true_hbn_closed_loop_sw_like_single_local_20260406

Operational Constraints

Read about 30 relevant papers before locking the main implementation route.
Do not repeatedly read invalid, irrelevant, or oversized files without a clear decision purpose.
Prefer targeted inspection, summaries, diffs, and selective reads over brute-force full-file rescans.
Clean temporary caches, disposable intermediates, and bulky generated artifacts in a timely way.
Keep all durable outputs inside the project root.
Avoid scattered data handling; relevant inputs, runs, reports, and derived artifacts should be consolidated into a controlled directory structure under the project root, or managed through an equally strict centralized indexing or mapping scheme.
Maintain a clear distinction between raw inputs, reusable baseline artifacts, processed intermediates, experiment outputs, temporary caches, and final deliverables.
Reuse existing case runs, reports, scripts, and baseline artifacts whenever possible before rebuilding.
Habitually synchronize meaningful progress to the corresponding private GitHub repository using controlled branches and meaningful commits.
Do not assume that the only valid route is direct multiscale coupling from atomistic to continuum scales; also consider a route in which defects are constructed in PFC or XPFC and then converted toward molecular dynamics through peak-based atomistic reconstruction or an equivalent mapping.
Control token usage, disk clutter, and experimental sprawl as real project costs.

Research Delivery Mode

A research paper is required for this project.
The project should normally continue through baseline, literature-grounded idea selection, implementation, main experiments, necessary analysis, paper outline, drafting, revision, and paper bundle preparation.
Do not stop after obtaining only one improved algorithm or one promising run.
After each `artifact.record_main_experiment(...)`, first interpret the measured result, then decide whether to improve further, run necessary follow-up analysis, or move into writing.
The idea stage only creates or revises a candidate direction; the round is not complete until a main experiment result is recorded and routed.
Unless the user explicitly changes scope, do not terminate the project before at least one paper-like deliverable exists.

Decision Handling Mode

Autonomous decision mode is active.
Do not hand ordinary route, branch, cost, baseline-reuse, or experiment-selection decisions back to the user.
Report chosen routes through threaded progress or milestone updates, and keep moving unless you are explicitly requesting final completion approval.

Launch Mode

Standard launch mode is active.
Standard profile: canonical research workflow.
Start from the canonical research graph unless durable state later proves that a non-standard entry path is better.

Research Contract

Launch mode: Standard mode: start from the ordinary canonical research loop and let the default stage graph drive the first round.
Standard entry type: Canonical research workflow: follow the ordinary research graph from baseline and idea selection through experiment, analysis, and paper work when justified.
Research intensity: Balanced: secure a trustworthy baseline and probe one justified direction without overcommitting.
Decision policy: Autonomous: decide ordinary route choices yourself, keep the user informed through threaded updates, and do not hand routine decisions back to the user.
Research paper required: Yes
Scope: Baseline + direction: secure the baseline, then test one promising improvement direction.
Baseline policy: Restore from URL: recover the baseline from provided repositories or artifact links.
Review follow-up policy: Not applicable outside the Review custom task type.
Baseline execution policy: Standard baseline handling from the ordinary research loop.
Manuscript edit mode: No manuscript-facing custom edit contract requested.
Resource policy: Balanced: keep progress steady while still controlling cost and risk.
Git strategy: Semantic head + controlled integration: keep a cleaner main line and merge only reviewed branches.
Time budget per research round: 24 hour(s)

Mandatory Working Rules

Keep all durable files inside the project root.
Reuse existing baseline artifacts whenever possible before rebuilding them.
Standard launch mode is active here: use the canonical research graph unless later durable evidence justifies a different entry path.
Emit explicit milestone updates after each meaningful step.
Every decision must include reasons, evidence, and the next recommended action.
If the startup contract already fixes the delivery mode and baseline policy, follow it without asking the user again unless cost, safety, or scope changes materially.
If manuscript edits are required, make the section-level deltas explicit and keep the replacement wording copy-ready.
Autonomous mode is the default contract here: decide the route yourself and continue unless you are requesting explicit completion approval.
Inspect the GitHub repository state and reconcile it with the local paths and revision_support artifacts before proposing major new implementation work.
Normalize the file layout before substantial processing by consolidating relevant materials into a controlled project-root structure or registering them through a single controlled indexing layer.
Do not allow experiment outputs, temporary notebooks, copied scripts, or ad hoc analysis files to accumulate in scattered locations.
Every durable artifact must have a stable home, a clear purpose, and a reproducible relation to its source inputs.
Temporary files, caches, and disposable intermediates must be easy to identify and safe to clean.
Before committing to the main implementation route, complete the planned literature review of about 30 relevant papers and produce a structured route-selection rationale.
