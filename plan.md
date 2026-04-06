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
| `/Users/bojingkai/Desktop/20250612-2` | external local source tree named by the user requirements and audits | inspect and selectively hydrate the required implementation files into the quest workspace | the current idea worktree lacks the expected `src/` implementation tree | high |
| quest-local experiment workspace under this idea branch | current execution surface | create the first quest-local implementation mirror and pilot control files here | downstream smoke, pilot, and main runs must live inside the quest root | medium |

## 4. Execution Design

- minimal experiment:
  - hydrate the required h-BN implementation entrypoints into the current idea worktree
  - confirm the intended ExTeP entrypoint and defect-space control surface
  - run one baseline-comparable smoke or pilot through the hydrated path
- smoke / pilot plan:
  - step 1: inspect the external local source tree and identify the minimum files needed for the typed h-BN ExTeP path
  - step 2: copy or reconstruct those files into the quest workspace in a controlled way
  - step 3: confirm the generated local entrypoint still targets the accepted `sw_like_single` baseline surface
  - step 4: run a bounded pilot using the user-provided remote `64` MPI x `2` OMP LAMMPS route
- full run plan:
  - after the hydrated smoke passes, introduce the literature-grounded defect-family / prior contract
  - launch the first baseline-comparable pilot or main run from the quest-local implementation tree
- expected outputs:
  - quest-local implementation mirror or controlled source mapping
  - updated `PLAN.md` and `CHECKLIST.md`
  - smoke or pilot command, logs, and remote outputs
  - durable run artifact and next decision
- stop condition:
  - stop the first pilot once a single valid baseline-comparable result or a decisive comparability failure is obtained
- abandonment condition:
  - if the implementation tree cannot be hydrated cleanly into the quest workspace
  - if the intended ExTeP entrypoint cannot preserve the accepted metric surface
  - if the first hydrated pilot is invalid after one concrete path fix
- strongest alternative hypothesis:
  - the near-term blocker is not defect-family design but missing quest-local implementation state; in that case the correct next action is controlled source recovery before any scientific pilot

## 5. Runtime Strategy

- command for smoke:
  - pending code hydration; the LAMMPS execution core is expected to remain `module load mpi/openmpi-x86_64` plus `mpirun -np 64 lmp_openmpi -in minimize.in -pk omp 2 -sf omp`
- command for main run:
  - pending code hydration and pilot confirmation
- expected runtime / budget:
  - code hydration and entrypoint confirmation should stay short
  - the first remote pilot should remain bounded before any larger search
- log / artifact locations:
  - quest-local worktree for implementation
  - quest-local run and artifact directories for pilot outputs
  - existing remote-smoke package reused when possible
- safe efficiency levers to use first:
  - reuse the accepted `sw_like_single` case and the existing remote smoke assets
  - keep the first pilot as a single-case or very small-case validation
  - preserve the user-supplied `64` MPI x `2` OMP layout for the first remote pass
- how existing tooling will be used efficiently:
  - reuse the accepted baseline package and remote command path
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
  - fall back to a smaller quest-local mirror built only from the minimum verified ExTeP entrypoints and accepted baseline assets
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
  - `code touchpoints listed`

## 8. Revision Log

| Time | What changed | Why it changed | Impact on comparability or runtime |
|---|---|---|---|
| 2026-04-06 | Replaced the baseline-stage plan with an experiment-stage plan tied to `idea-9b37276b` | The durable idea line is now selected and the next stage is experiment | The quest now plans a code-hydration plus pilot path instead of another baseline verification loop |
| 2026-04-06 | Added code-hydration as an explicit precondition | The current idea worktree does not yet contain the expected implementation tree | Prevents launching a fake pilot from a non-existent code path |
