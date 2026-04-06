# PLAN

## 1. Objective

- run id:
  - `pilot-hbn-extep-defectspace-001`
- selected idea in `1-2` sentences:
  - The first mainline should use the typed h-BN ExTeP defect-space workflow as the primary experiment family.
  - XPFC stays auxiliary until species-aware reconstruction is stronger; the immediate goal is a literature-grounded defect-family / prior pilot that preserves the accepted baseline contract.
- user's core requirements:
  - keep all durable outputs inside this quest root
  - reuse existing h-BN artifacts before rebuilding
  - use the user-provided remote server route when it is the cheapest trustworthy way to run the LAMMPS path
  - ground route selection in about `30` relevant papers before committing the main implementation route
- non-negotiable user constraints:
  - do not silently change the accepted metric contract
  - do not pretend the current XPFC PoC is already chemistry-complete
  - do not scatter implementation state outside the quest root
- research question:
  - Can a literature-grounded redesign of the h-BN defect family / prior space be executed through the typed ExTeP path while keeping the accepted baseline metrics comparable?
- null hypothesis:
  - After code hydration and pilot setup, the literature-grounded defect-prior redesign does not produce a valid baseline-comparable run or offers no cleaner evidence path than the accepted baseline.
- alternative hypothesis:
  - Once the code path is hydrated into the quest workspace, a literature-grounded h-BN defect-space pilot can run cleanly and become the first defensible main experiment line.

## 2. Baseline And Comparability

- baseline id:
  - `hbn-local-poc-20260406`
- baseline variant:
  - `sw_bn_like_single`
- dataset / split:
  - accepted typed h-BN `sw_like_single` case as the anchor case for the first pilot
- primary metric:
  - `youngs_modulus_gpa`
- required metric keys:
  - `youngs_modulus_gpa`
  - `fracture_strength_gpa`
  - `toughness_gj_m3`
  - `formation_energy_proxy_ev`
  - `formation_energy_per_event_ev`
  - `event_actual_total`
  - `input_atoms`
  - `input_b`
  - `input_n`
  - `minimized_atoms`
  - `minimized_b`
  - `minimized_n`
  - `is_valid`
- comparability risks:
  - the current idea worktree does not yet contain the expected implementation tree
  - defect-family changes could silently alter case identity or typed-species integrity
  - the current formation-energy surface is still a proxy and must not be over-claimed

## 3. Code Translation Plan

Map the idea into concrete code changes.

| Path | Current role | Planned change | Why this is needed | Risk |
|---|---|---|---|---|
| `artifacts/idea/literature_survey.md` | literature-grounded route contract | keep read-only, use as design evidence | defect priors must follow the surveyed h-BN literature | medium |
| `artifacts/idea/route_selection.md` | selected-route contract | keep read-only, use as execution boundary | experiment must follow the chosen mainline and not drift back into open ideation | low |
| `baselines/imported/hbn-local-poc-20260406/json/metric_contract.json` | accepted comparison contract | keep read-only | all pilot outputs must remain baseline-comparable | low |
| `src/multiscale_modules/` | quest-local imported h-BN workflow and backend subtree | imported as the main implementation mirror for this run line | contains the HBN workflow, backend, and optional XPFC bridge code | medium |
| `src/testing/`, `src/rw_lab/`, `src/utils/`, `src/lammps_scripts/` | quest-local imported support subtree | imported together with the main subtree | required by the ExTeP backend and remote LAMMPS case generation path | medium |
| `src/optimization/hbn_defect_space.py` | literature-grounded defect-space controller | imported as a narrow single-file dependency instead of mirroring the full `optimization/` tree | preserves the selected defect-space contract without copying the external `31G` optimization tree | low |
| `experiments/main/pilot-hbn-extep-defectspace-001/scripts/run_hbn_sw_like_single_remote.py` | quest-local pilot runner | create and maintain here | gives this run line a stable quest-local pilot entrypoint | medium |
| `experiments/main/pilot-hbn-extep-defectspace-001/scripts/remote_lammps_wrapper.sh` | remote LAMMPS bridge | create and maintain here | the backend itself is local-only, so remote execution must be wrapped explicitly | medium |
| `experiments/main/pilot-hbn-extep-defectspace-001/source_import_manifest.md` | source-hydration record | create and maintain here | makes the selected import route durable and auditable | low |

## 4. Execution Design

- minimal experiment:
  - keep the selected minimal h-BN implementation subtree inside this run worktree
  - wire one quest-local pilot runner to one explicit remote LAMMPS wrapper
  - run one baseline-comparable remote smoke through the quest-local runner
- smoke / pilot plan:
  - step 1: validate that the copied quest-local runner imports the selected HBN workflow and backend cleanly
  - step 2: validate that the remote wrapper is present, executable, and points at the user-provided `64` MPI x `2` OMP route
  - step 3: confirm the quest-local runner still targets the accepted `sw_like_single` baseline surface
  - step 4: run a bounded remote smoke through the quest-local wrapper and copy back the outputs
- full run plan:
  - after the quest-local remote smoke passes, introduce the literature-grounded defect-family / prior contract through the same runner surface
  - launch the first baseline-comparable pilot or main run from this run worktree rather than the old idea branch
- expected outputs:
  - quest-local imported source subtree and source import manifest
  - updated `PLAN.md`, `CHECKLIST.md`, and `status.md`
  - quest-local pilot runner and remote wrapper
  - smoke command, logs, and copied-back remote outputs
  - durable run artifact and next decision
- stop condition:
  - stop the first pilot once a single valid baseline-comparable result or a decisive comparability failure is obtained
- abandonment condition:
  - if the implementation tree cannot be hydrated cleanly into the quest workspace
  - if the intended ExTeP entrypoint cannot preserve the accepted metric surface
  - if the first hydrated pilot is invalid after one concrete path fix
- strongest alternative hypothesis:
  - the near-term blocker is not defect-family design but remote execution plumbing; in that case the correct next action is wrapper validation before any scientific pilot

## 5. Runtime Strategy

- command for smoke:
  - `python experiments/main/pilot-hbn-extep-defectspace-001/scripts/run_hbn_sw_like_single_remote.py --mode smoke`
- command for main run:
  - pending smoke confirmation and literature-grounded defect-family expansion on the same quest-local runner surface
- expected runtime / budget:
  - local import and wrapper validation should stay short
  - the first remote pilot should remain bounded before any larger search
- log / artifact locations:
  - `experiments/main/pilot-hbn-extep-defectspace-001/` for runner, wrapper, and local outputs
  - quest-local `artifacts/` for durable stage records
  - remote case directory under the wrapper-configured remote root, copied back into the quest-local case dir after execution
- safe efficiency levers to use first:
  - reuse the accepted `sw_like_single` case as the first smoke surface
  - keep the imported source subtree minimal instead of mirroring the external `31G` tree
  - preserve the user-supplied `64` MPI x `2` OMP layout for the first remote pass
- how existing tooling will be used efficiently:
  - reuse the accepted baseline package and the existing remote-smoke ssh/module-load pattern
  - avoid touching XPFC as a mainline dependency during the first pilot

Monitoring and sleep plan:

- wait cadence:
  - `60s`
  - `120s`
  - `300s`
  - `600s`
  - `1800s`
- health signals that justify continuing to monitor:
  - the hydrated entrypoint resolves correctly
  - remote logs advance past input parsing
  - required outputs appear without typed-species drift
- conditions that trigger kill / relaunch:
  - wrong source tree or missing entrypoint after hydration
  - non-comparable case identity
  - repeated identical LAMMPS failure after one concrete correction

## 6. Fallbacks And Recovery

- if the intended source hydration fails:
  - fall back to an even narrower quest-local mirror centered only on the runner, backend, workflow, and LAMMPS scripts
- if hardware or memory is tighter than expected:
  - keep the same accepted case identity and reduce only the pilot breadth, not the metric contract
- if the code path is wrong after smoke:
  - fix the path once, rerun the bounded smoke, then stop and record the blocker if it still fails
- if the first full run becomes non-comparable:
  - classify it as invalid, record the failure, and revise the plan before relaunch

## 7. Checklist Link

- checklist path:
  - `CHECKLIST.md`
- next unchecked item:
  - `calibrated broader pilot defined`

## 8. Revision Log

| Time | What changed | Why it changed | Impact on comparability or runtime |
|---|---|---|---|
| 2026-04-06 | Replaced the baseline-stage plan with an experiment-stage plan tied to `idea-9b37276b` | The durable idea line is now selected and the next stage is experiment | The quest now plans a code-hydration plus pilot path instead of another baseline verification loop |
| 2026-04-06 | Added code-hydration as an explicit precondition | The current idea worktree does not yet contain the expected implementation tree | Prevents launching a fake pilot from a non-existent code path |
| 2026-04-06 | Moved implementation work onto `run/pilot-hbn-extep-defectspace-001` and imported the minimum quest-local source subtree | Durable main-experiment preparation should not continue on the idea branch, and the external full `src` tree is too large to mirror wholesale | Keeps the run line isolated while avoiding a noisy `31G` source import |
| 2026-04-06 | Switched the first smoke path to a quest-local remote wrapper | The HBN backend supports local `mpirun` flags but does not natively handle `ssh + module load` | Preserves the selected workflow while routing the actual LAMMPS job onto the user-provided server |
| 2026-04-06 | Completed the first quest-local remote smoke and reclassified the blocker from engineering setup to defect-semantic calibration | The remote path and baseline comparison surface are now trusted, but the metric signal is mixed and SW_BN_like remains proof-of-concept | The next iteration should improve scientific fidelity before spending more compute on a broader sweep |
