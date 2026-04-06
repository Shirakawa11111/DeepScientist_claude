# Source Import Manifest

## Purpose

Document the quest-local import route for `run/pilot-hbn-extep-defectspace-001`.

## External Source Root

- `/Users/bojingkai/Desktop/20250612-2`

## Selected Import Route

- Imported `src/multiscale_modules/`
- Imported `src/testing/`
- Imported `src/rw_lab/`
- Imported `src/utils/`
- Imported `src/lammps_scripts/`
- Imported `src/optimization/hbn_defect_space.py`
- Imported the external `run_true_hbn_sw_like_single_smoke_local_20260406.py` script as a quest-local reference under `experiments/main/pilot-hbn-extep-defectspace-001/scripts/`

## Why This Route Won

- The external full `src/` tree is about `31G`, so a whole-tree mirror would add too much disk noise to the quest.
- The HBN workflow/backend subtree itself is small enough to vendor into the run worktree.
- The selected route preserves the literature-grounded ExTeP h-BN mainline while keeping all new durable execution state inside the quest root.

## Explicitly Excluded

- The external full `src/optimization/` tree, because it dominates the `31G` footprint and is not needed for the first pilot.
- External `tmp/` caches and historical scratch directories.
- External `revision_support/` output packages, except for the one runner script used as a reference seed.
- `src/pristine_graphene_reference/`, because the first h-BN smoke keeps `match_graphene_reference_extent=False`.

## Immediate Consumers

- `experiments/main/pilot-hbn-extep-defectspace-001/scripts/run_hbn_sw_like_single_remote.py`
- `experiments/main/pilot-hbn-extep-defectspace-001/scripts/remote_lammps_wrapper.sh`
