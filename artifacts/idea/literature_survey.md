# Idea Literature Survey

## Pass Identity

- stage: `idea`
- status: `in_progress`
- baseline anchor:
  - `hbn-local-poc-20260406`
  - variant `sw_bn_like_single`
- purpose:
  - compress the current h-BN migration route frontier before a broader external paper sweep
  - avoid promoting an idea before the literature floor is met

## Reused Prior Survey Coverage

This pass reuses quest-local and imported local-worktree evidence that already frames the h-BN migration problem:

- imported baseline contract and verification:
  - `baselines/imported/hbn-local-poc-20260406/json/metric_contract.json`
  - `baselines/imported/hbn-local-poc-20260406/verification.md`
- imported local worktree audit / planning documents:
  - `/Users/bojingkai/Desktop/20250612-2/revision_support/hbn_00_audit/hbn_migration_gap_report.md`
  - `/Users/bojingkai/Desktop/20250612-2/revision_support/hbn_03_xpfc/hbn_xpfc_migration_plan.md`

## Newly Added Evidence From This Pass

### Local document findings

- The strongest blocker is still chemistry-aware reconstruction, not raw structural relaxation.
- The current single-field / graphene-like XPFC path is not strong enough to serve as the main h-BN defect-physics route.
- A minimal `n + eta` XPFC bridge is plausible as an auxiliary bridge or ablation, but not yet as the main scientific mechanism family.
- A full binary XPFC route remains possible later, but it is slower and less justified for the immediate next main experiment.

### Local code findings

- The most mature executable path already in the repo is the ExTeP defect-mixture pipeline.
- The current backend can already:
  - generate typed h-BN specimens
  - inject several defect families
  - run minimization and tensile protocols
  - expose optimization-facing metrics such as modulus, strength, toughness, `rho_loss`, and `delta_stoich`
- The XPFC path is present only as a proof-of-concept bridge:
  - structural evolution still follows a graphene-like model
  - chemistry field handling is weak
  - reconstruction and defect semantics are not yet claim-ready
- Some outputs remain too weak for strong paper claims:
  - `bending_rigidity` is effectively unset
  - formation energy is still a symmetric pristine-reservoir proxy
  - defect placement logic is partly heuristic and may confound mechanism claims

### Newly added external paper seeds

The following papers have now been verified as seed literature items for the next scout pass:

1. `0910.0714` - *Amplitude expansion of the binary phase field crystal model*
   - why it matters:
     - baseline theory seed for binary PFC amplitude formulations
     - relevant to whether a binary-field route is principled enough to revisit later
2. `1006.1332` - *Phase field crystal dynamics for binary systems: Derivation from dynamical density functional theory, amplitude equation formalism, and applications to alloy heterostructures*
   - why it matters:
     - stronger binary PFC / DDFT bridge for concentration-aware dynamics
     - useful for judging whether the current XPFC bridge can become chemically meaningful
3. `1301.2104` - *Mechanics and Tunable Bandgap by Straining in Single-Layer Hexagonal Boron-Nitride*
   - why it matters:
     - h-BN mechanics seed for modulus / bending-side comparison surfaces
     - useful as a non-defect mechanical baseline when later interpreting ExTeP outputs

These three papers are not enough for promotion. They only establish a verified starting triad across:

- binary PFC foundations
- concentration-aware continuum modeling
- h-BN mechanics baselines

## Current Bottleneck Classification

- framing: `problem-first`
- bottleneck:
  - choose a research direction that is publishable and feasible without pretending the XPFC coupling is already chemically faithful
- validation cost:
  - `slow-check`
  - reason: each serious route will eventually require non-trivial LAMMPS / ExTeP runs and literature-backed claim framing

## Current Frontier

### Incumbent

- `route_a_extep_defect_space_mainline`
- summary:
  - treat the ExTeP h-BN defect-space search as the main experiment family
  - focus on defect-mixture search and trustworthy mechanical / stoichiometric trends
- why it is incumbent now:
  - strongest implemented path in the current repo
  - already compatible with the accepted baseline
  - does not depend on pretending the current XPFC PoC is chemically complete

### Serious alternatives

- `route_b_extep_mainline_plus_protocol_robustness`
  - keep ExTeP as the mainline, but make the near-term contribution center on protocol robustness and calibration
  - attractive because it is highly feasible, but novelty may be weaker unless the literature shows a clear gap
- `route_c_xpfc_bridge_auxiliary`
  - use XPFC as a bridge / preprocessing / reconstruction auxiliary line with ExTeP downstream validation
  - promising as an ablation or infrastructure contribution, but currently too weak to carry the main claim alone

### Deferred route

- `route_d_full_binary_xpfc_primary`
  - serious long-term route
  - not preferred for the next round because it expands model risk before the literature and validation chain are ready

### Rejected-for-now route

- `route_e_current_single_field_xpfc_primary`
  - rejected because the current path is chemistry-blind and cannot yet defend h-BN defect claims

## Provisional Ranking

1. `route_a_extep_defect_space_mainline`
2. `route_b_extep_mainline_plus_protocol_robustness`
3. `route_c_xpfc_bridge_auxiliary`

## Why Now

- The baseline gate is now durably confirmed.
- The repo already contains a runnable ExTeP-centered h-BN path, so the next best action is to test whether literature supports turning that path into the first main experiment line.
- The current XPFC implementation is useful enough to keep in the frontier, but not strong enough to dominate it before a real paper sweep.

## Main Residual Risks

- The current frontier is still under-supported by external literature coverage.
- Existing h-BN energetics and bending-side outputs are not yet strong enough for broad claims.
- Without a paper sweep, robustness/calibration and defect-search routes may look more novel than they really are.

## Still-Missing Or Unresolved Overlaps

The mandatory external literature sweep is still missing for:

- h-BN defect engineering and mechanical-property optimization papers
- h-BN PFC / XPFC / phase-field / coarse-grained defect modeling papers
- multiscale reconstruction or continuum-to-atomistic mapping papers relevant to binary lattices
- papers that already optimize defect mixtures or stoichiometry-aware defect distributions in h-BN or adjacent materials
- papers that separate structural density from species / occupancy fields in binary crystal field models

No idea should be promoted until this pass records at least `5` and usually `5-10` directly usable papers, then expands toward the user-required ~`30` paper neighborhood for route selection.

## Recommended Next Anchor

- open companion `scout`
- build the first external literature batch around:
  - h-BN defect mechanics
  - binary PFC / XPFC or phase-field crystal reconstruction
  - multiscale h-BN defect-to-mechanics pipelines
- after that sweep, return to `idea` and decide whether the incumbent remains the ExTeP mainline or whether an XPFC-bridge route gains enough support

## Promotion Rule

- no idea promoted yet
- no paper outline seeded yet
- promote only after the literature floor is met and the winner still dominates on defensibility, feasibility, and expected evidence-per-run
