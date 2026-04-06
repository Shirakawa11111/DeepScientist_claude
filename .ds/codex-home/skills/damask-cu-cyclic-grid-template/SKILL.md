---
name: damask-cu-cyclic-grid-template
description: Use when the user wants to build, run, monitor, fetch, or visualize a DAMASK_grid single-crystal copper cyclic-loading case with a structured config instead of hand-editing geometry/material/load/numerics YAML files. This skill is for configurable Cu grid cases, including optional initial orientation-perturbation fields, and it must preserve the required outputs for IPF, GROD, GND, and hysteresis plotting.
---

# Damask Cu Cyclic Grid Template

## Overview

This skill standardizes a configurable single-crystal Cu `DAMASK_grid` workflow around one structured `case_config.yaml`.
Use it when the user wants to vary specimen size, cell count, loading substeps, cycle count, or crystal orientation without manually editing multiple DAMASK input files.

This skill is intentionally for `DAMASK_grid`, not `DAMASK_mesh`.
If the user asks for FEM/mesh, treat that as outside this skill.

## Parameter Contract

Work from [case_config_template.yaml](assets/case_config_template.yaml).
The configurable inputs are:

- `geometry.cells`: voxel counts `[nx, ny, nz]`
- `geometry.size_um`: physical specimen size `[sx, sy, sz]`
- `orientation.sample_axes_crystal`: crystallographic directions aligned with sample axes
- `orientation.perturbation`: optional initial orientation-spread field over a configurable material grid
- `load.cycles`: number of repeated cycles
- `load.steps`: substeps per cycle, each with boundary conditions, `t`, `N`, and `f_out`
- `case.remote_host`, `case.remote_root`, `case.omp_threads`, `case.cpu_offset`
- `postprocess.slice_axis` and `postprocess.hysteresis.component`

Do not ask the user to provide a quaternion unless they explicitly want that level of control.
Prefer `orientation.sample_axes_crystal`.

Orientation is under-defined if the user gives only one crystal direction.
Require at least two of `RD`, `TD`, `ND`.
The scripts derive the third axis automatically and write the resolved quaternion into `case_config.yaml`.

If the user wants a non-ideal initial field, use `orientation.perturbation`:

- `enabled: true`
- `material_grid: [mx, my, mz]` for the number of independent orientation bins
- `stddev_deg` for the Gaussian axis-angle spread
- `frame: sample` unless the user explicitly wants crystal-frame perturbations

Use `material_grid: [1, 1, 1]` for a perfect single crystal.
Use larger values only when the user explicitly wants symmetry breaking or initial orientation scatter.

## Guaranteed Outputs

The case builder always enforces these result fields:

- Mechanical outputs: `F`, `P`, `F_p`, `O`
- Plastic outputs: `xi_sl`, `gamma_sl`

This is mandatory because:

- `IPF` needs `O`
- `GROD` needs `O`
- `GND` needs `F_p`
- `Hysteresis` needs `F` and `P`

Do not remove these outputs even if the user changes other material parameters.

## Cu Material Guardrails

For the default FCC Cu `phenopowerlaw` setup with `N_sl: [12]`, keep `h_sl-sl` at 7 coefficients:

```yaml
h_sl-sl: [1, 1, 5.123, 0.574, 1.123, 1.123, 1]
```

Do not shorten this list to 6 values.

## Workflow

### 1. Build The Case

Use:

```bash
PYTHONPATH="/Users/bojingkai/Desktop/单晶铜拉伸模拟/damask-3.0.2/python" \
/opt/homebrew/anaconda3/bin/python \
/Users/bojingkai/Desktop/单晶铜拉伸模拟/tools/skills/damask-cu-cyclic-grid-template/scripts/build_case_from_config.py \
  --config /path/to/case_config.yaml
```

This generates a local case directory containing:

- `geometry.vti`
- `material.yaml`
- `numerics.yaml`
- `load.yaml`
- `case_config.yaml`
- `case_manifest.json`

### 2. Launch On The Remote Server

Use:

```bash
/Users/bojingkai/Desktop/单晶铜拉伸模拟/tools/skills/damask-cu-cyclic-grid-template/scripts/launch_remote_grid_from_config.sh \
  --config /path/to/case_config.yaml
```

Add `--kill-mesh` only if the user explicitly wants any running FEM job stopped first.

### 3. Monitor Progress

Use:

```bash
/Users/bojingkai/Desktop/单晶铜拉伸模拟/tools/skills/damask-cu-cyclic-grid-template/scripts/watch_remote_case.sh \
  --case-dir /remote/case/dir \
  --jobname case_jobname
```

Use `--mode log` for the live log stream.
Default mode is a looped status view based on `ps`, `.sta`, and `run_omp*.log`.

### 4. Fetch Results Back To Local

Use:

```bash
/Users/bojingkai/Desktop/单晶铜拉伸模拟/tools/skills/damask-cu-cyclic-grid-template/scripts/fetch_remote_case.sh \
  --case-dir /remote/case/dir \
  --local-root /local/output/root
```

### 5. Render The Standard Bundle

Use:

```bash
/Users/bojingkai/Desktop/单晶铜拉伸模拟/tools/skills/damask-cu-cyclic-grid-template/scripts/render_case_bundle.sh \
  --case-dir /local/case/dir
```

This produces a standard bundle with:

- `RAWCELL2D`: strict raw-cell IPF, GROD, and GND maps
- `RAWCELL3D/viewer.html`: strict raw-cell 3D face viewer
- `HYSTERESIS`: `hysteresis.csv` and `hysteresis.png`

## Visualization Standard

Use the strict raw-cell standard only:

- 2D maps are the quantitative standard
- 3D HTML is for angular inspection only
- No interpolation or smoothing when rendering cell values

Do not fall back to the older smooth `skill3d` or `spin3d` style outputs when using this skill.

## References

Read [config-schema.md](references/config-schema.md) when you need the exact config structure and field meanings.
