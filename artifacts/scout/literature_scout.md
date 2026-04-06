# Literature Scout

## Pass Objective

Close the most important literature gaps that still block the post-pilot idea line from becoming a defensible next experiment. This pass focuses on four missing clusters:

- h-BN defect engineering and defect-generation priors
- vacancy-specific yield and defect-density realism
- binary / structural PFC support for graphene-hBN-like heterostructures
- multiscale bridge evidence for keeping XPFC or PFC auxiliary rather than primary

## What Was Already Known

- The first remote ExTeP pilot is trustworthy but only `mixed_valid_pilot`.
- The dominant bottleneck is now h-BN defect semantics, not remote execution.
- The local worktree arXiv cache had drifted and contained one irrelevant paper, which has now been removed.
- The route still needs a broader paper neighborhood before the ExTeP line can be treated as fully locked.

## Newly Shortlisted Papers In This Pass

1. `2107.02254` - *Engineering optically active defects in hexagonal boron nitride using focused ion beam and water*
   - why it matters:
     - gives a process-level view of how irradiation, substrate interaction, and post-treatment change defect formation in h-BN
     - supports using experimental defect-creation mechanisms to shape defect priors instead of relying on purely graphene-transferred heuristics
   - route implication:
     - strengthens the ExTeP semantics-repair line because defect priors can now be anchored to experimentally observed formation pathways

2. `2501.18481` - *Quantifying the creation of negatively charged boron vacancies in He-ion irradiated hexagonal boron nitride*
   - why it matters:
     - provides a quantitative lower bound for how often irradiation-created vacancies become optically active `V_B^-`
     - helps distinguish raw vacancy creation from the subset of defects that actually survive as experimentally relevant states
   - route implication:
     - useful for defect-density priors and for avoiding overconfident vacancy-population assumptions in the next pilot

3. `2503.18894` - *Defect Engineering in Large-Scale CVD-Grown Hexagonal Boron Nitride: Formation, Spectroscopy, and Spin Relaxation Dynamics*
   - why it matters:
     - shows that defect outcomes in h-BN depend strongly on particle type, irradiation conditions, substrate support, and thickness
     - distinguishes boron vacancies from anti-site nitrogen-vacancy signatures and additional dark defects
   - route implication:
     - reinforces that the next semantics-repair pass should use a richer defect taxonomy, not one generic vacancy bucket

4. `1908.05564` - *Phase field crystal model for heterostructures*
   - why it matters:
     - directly models graphene-hBN lateral heterostructures with a multicomponent PFC formulation
     - reports realistic interface continuity, relative moduli, and zigzag-favored interfaces
   - route implication:
     - keeps binary PFC / XPFC scientifically alive as an auxiliary bridge and later alternative, but still as a support line rather than the immediate main claim

5. `1509.02820` - *A New Structural Phase Field Crystal Approach for Modelling Graphene*
   - why it matters:
     - gives a structural PFC mechanism for bond-angle-controlled two-dimensional lattices and defect-bearing polycrystals
     - explains why structural PFC can remain useful for auxiliary defect-generation or reconstruction studies even when chemistry awareness is incomplete
   - route implication:
     - supports keeping the PFC family in the frontier, but does not remove the need for h-BN-specific semantic repair on the ExTeP side

6. `2512.11206` - *Machine learned potential for defected single layer hexagonal boron nitride*
   - why it matters:
     - gives directly h-BN-specific defect and grain-boundary dynamics, including a first-step `4|8` grain-boundary activation barrier around `2.2 eV`
     - helps constrain which defect or grain-boundary transformations should be treated as kinetically slow instead of freely mobile
   - route implication:
     - strengthens the next semantics-repair pass by adding motion and barrier realism, not just static defect taxonomy

7. `1710.05790` - *Study of Uniaxial Tensile Properties of Hexagonal Boron Nitride Nanoribbons*
   - why it matters:
     - directly ties vacancy defects to reduced tensile strength and strain in h-BN under MD
     - provides a simple defect-to-mechanics direction of effect for the modulus / strength / toughness side of the next pilot
   - route implication:
     - reduces uncertainty about whether vacancy-heavy priors should be expected to weaken mechanical response

8. `1806.07936` - *Heat transport in pristine and polycrystalline single-layer hexagonal boron nitride*
   - why it matters:
     - shows a concrete PFC-to-MD bridge on h-BN, where large-scale bicrystalline and polycrystalline samples are generated with PFC and then evaluated with atomistic MD
     - supports the credibility of keeping a PFC-generated auxiliary route alive for later multiscale reconstruction or analysis
   - route implication:
     - strengthens the auxiliary multiscale bridge story without displacing the ExTeP mainline

## Updated Judgment

- The new h-BN defect-engineering papers strengthen the case for a literature-grounded defect-family and prior redesign before the next main pilot.
- The new defect-dynamics and tensile-response papers make the next pilot constraints more concrete:
  - some grain-boundary motions are kinetically costly
  - vacancy defects should not be treated as mechanically neutral
- The new PFC papers strengthen the auxiliary value of binary / structural PFC for graphene-hBN-like interfaces and reconstruction thinking.
- They do **not** overturn the current ranking:
  - ExTeP semantics-repair-first remains the best immediate line
  - XPFC / PFC remains auxiliary or later-branch material

## Remaining Missing Clusters

- h-BN defect migration barriers and transformation pathways beyond the first grain-boundary mobility anchors now collected
- tensile / fracture-side studies that connect a broader set of h-BN defect families to modulus, strength, and toughness changes
- direct h-BN-specific PFC / XPFC or chemistry-aware coarse-grained models
- continuum-to-atomistic reconstruction papers for binary two-dimensional lattices

## Recommended Next Anchor

- continue `idea` with companion `scout`
- use the next paper sweep to fill the four missing clusters above
- after that sweep, turn the defect-family and prior redesign into a concrete semantics-repaired pilot package
