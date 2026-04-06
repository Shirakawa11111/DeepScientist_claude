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

### Newly added external paper batch

The following papers have now been verified as directly usable literature items for the current idea/scout pass:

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
4. `2204.11671` - *Universal polarization energies for defects in monolayer, surface and bulk hexagonal boron nitride : A finite-size fragments GW approach*
   - why it matters:
     - adds a defect-energetics / layer-screening anchor for h-BN
     - directly warns that monolayer defect energetics do not transfer to few-layer or bulk h-BN without a screening correction
5. `2404.07166` - *Defect-engineering hexagonal boron nitride using low-energy Ar+ irradiation*
   - why it matters:
     - provides empirical defect-type distributions for h-BN vacancy engineering
     - useful for choosing realistic defect priors instead of purely heuristic mixture assumptions
6. `1908.09404` - *Phase ordering, transformation, and grain growth of two-dimensional binary colloidal crystals: A phase field crystal modeling*
   - why it matters:
     - adds a binary sublattice-ordering PFC reference focused on two-dimensional ordered phases and topological defects
     - supports the view that a binary-field route is principled, but still generic rather than h-BN-specific
7. `PRB 93, 035447 (2016)` - *Structural phase field crystal approach for modeling graphene and other two-dimensional structures*
   - why it matters:
     - shows that structural PFC / XPFC can stabilize graphene-like two-dimensional lattices with defect-sensitive microstructures
     - supports keeping the current XPFC bridge as an auxiliary route, but the paper is still graphene-oriented rather than chemistry-aware h-BN modeling
8. `PRMaterials 1, 053407 (2017)` - *Generalization of the binary structural phase field crystal model*
   - why it matters:
     - extends binary XPFC with better binary correlation phenomenology and non-ideal mixing
     - relevant to the long-term binary XPFC route, but still does not by itself solve h-BN-specific chemistry or reconstruction claims

This first usable batch now covers:

- binary PFC amplitude and DDFT foundations
- binary / structural XPFC improvements for two-dimensional lattices
- h-BN mechanics, defect distributions, and layer-dependent defect energetics

The hard literature floor for a first serious route comparison is now met at a minimal level, but the user-required broader neighborhood of about `30` papers is still far from complete. The current batch is enough to keep ranking the frontier; it is not enough yet for a final promoted idea package.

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

## Literature Implication From The New Batch

- The incumbent remains `route_a_extep_defect_space_mainline`.
- The new h-BN papers strengthen the need for realistic defect statistics and layer-aware energetics, which fits the current ExTeP line better than the present XPFC PoC.
- The new structural / binary XPFC papers justify keeping `route_c_xpfc_bridge_auxiliary` alive, but they still support it as a bridge or reconstruction-enabler rather than as the main immediate claim.
- `route_b_extep_mainline_plus_protocol_robustness` remains viable, but the new batch still does not show a stronger novelty case than the main ExTeP defect-space route.

## Post-Pilot Evidence Update

- A first quest-local remote pilot has now completed on the ExTeP h-BN line and is durable under `experiments/main/pilot-hbn-extep-defectspace-001/`.
- That pilot changed the bottleneck:
  - the remote execution path and baseline comparability are now trusted
  - the dominant remaining risk is no longer execution readiness
  - the dominant remaining risk is h-BN defect semantics and literature-calibrated prior design
- The pilot is only `mixed_valid_pilot`, so the current literature batch should now be used to decide the next *repair-first* continue-line, not to justify immediate large-scale lock-in.

## Why Now

- The baseline gate is now durably confirmed.
- The repo already contains a runnable ExTeP-centered h-BN path, so the next best action is to test whether literature supports turning that path into the first main experiment line.
- The current XPFC implementation is useful enough to keep in the frontier, but not strong enough to dominate it before a real paper sweep.

## Main Residual Risks

- The current frontier is now only minimally supported by external literature coverage; the broader neighborhood is still missing.
- Existing h-BN energetics and bending-side outputs are not yet strong enough for broad claims.
- Without a paper sweep, robustness/calibration and defect-search routes may look more novel than they really are.

## Still-Missing Or Unresolved Overlaps

The mandatory external literature sweep is still missing for:

- h-BN defect engineering and mechanical-property optimization papers
- h-BN PFC / XPFC / phase-field / coarse-grained defect modeling papers
- multiscale reconstruction or continuum-to-atomistic mapping papers relevant to binary lattices
- papers that already optimize defect mixtures or stoichiometry-aware defect distributions in h-BN or adjacent materials
- papers that separate structural density from species / occupancy fields in binary crystal field models

The minimum `5`-paper floor is now reached, but no idea should be promoted until this pass expands toward the user-required ~`30` paper neighborhood and checks the nearest overlaps for disconfirming evidence.

## Recommended Next Anchor

- open companion `scout`
- build the first external literature batch around:
  - h-BN defect mechanics
  - binary PFC / XPFC or phase-field crystal reconstruction
  - multiscale h-BN defect-to-mechanics pipelines
- after that sweep, return to `idea` and decide whether the incumbent remains the ExTeP mainline or whether an XPFC-bridge route gains enough support

## Promotion Rule

- no paper outline seeded yet
- a post-pilot continue-line may be promoted now only as a *conditional* idea branch focused on semantics repair and literature closure
- do not treat that follow-on idea as a final lock of the main implementation route until the broader sweep is extended toward the user-required ~`30` paper neighborhood and the winner still dominates on defensibility, feasibility, and expected evidence-per-run
