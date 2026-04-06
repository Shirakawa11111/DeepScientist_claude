# Config Schema

## Top Level

The workflow is driven by one YAML file with these sections:

- `case`
- `geometry`
- `orientation`
- `material`
- `numerics`
- `load`
- `postprocess`

## `case`

Runtime and remote-launch parameters.

Required or strongly recommended fields:

- `name`: base name for the case
- `local_root`: local directory for generated input sets
- `remote_host`: SSH target such as `rc@192.168.196.40`
- `remote_root`: remote simulation root directory
- `omp_threads`: OpenMP thread count for `DAMASK_grid`
- `cpu_offset`: first CPU index for `taskset`
- `damask_grid_bin`: full remote path to `DAMASK_grid`

## `geometry`

- `cells`: voxel counts `[nx, ny, nz]`
- `size_um`: physical dimensions `[sx, sy, sz]` in micrometers
- `origin_um`: optional origin in micrometers

The case builder writes `geometry.vti` from these fields.

## `orientation`

- `lattice`: usually `cF` for Cu
- `sample_axes_crystal`: at least two of `RD`, `TD`, `ND`
- `perturbation`: optional initial orientation-spread field

Example:

```yaml
orientation:
  lattice: cF
  sample_axes_crystal:
    RD: [1, 1, 1]
    TD: [-1, -1, 2]
  perturbation:
    enabled: true
    distribution: gaussian_axis_angle
    frame: sample
    material_grid: [200, 1, 200]
    stddev_deg: 0.35
    seed: 20260313
```

Notes:

- One direction alone is not enough to define a 3D crystal orientation.
- The builder derives the missing third axis and writes the resolved quaternion back into the generated `case_config.yaml`.
- `material_grid` defines the number of independent material-orientation bins `[mx, my, mz]`.
- `material_grid: [1, 1, 1]` gives one perfect single-crystal orientation.
- `material_grid: [200, 1, 200]` gives `40000` material entries with blockwise assignment in the full geometry.
- `stddev_deg` is the Gaussian standard deviation of the initial axis-angle perturbation.
- `frame: sample` left-multiplies the perturbation onto the base orientation; `frame: crystal` right-multiplies it.

## `material`

This section stores the Cu constitutive parameters and enforced outputs.

Important fields:

- `phase_name`
- `homogenization_name`
- `lattice`
- `rho`
- `mechanical_output`
- `plastic_output`
- `elastic`
- `plastic`

The scripts always preserve the required outputs for `IPF/GROD/GND/hysteresis`.
For FCC Cu with `N_sl: [12]`, keep `plastic.h_sl-sl` at 7 values. The template default is:

```yaml
h_sl-sl: [1, 1, 5.123, 0.574, 1.123, 1.123, 1]
```

## `numerics`

This section maps directly to:

```yaml
solver:
  grid:
    mechanical:
      ...
```

Example:

```yaml
numerics:
  grid:
    mechanical:
      N_iter_max: 300
```

## `load`

The load structure is cycle-based.

Required fields:

- `solver_mechanical`
- `cycles`
- `steps`

Each item in `steps` is repeated once per cycle.

Each step should include:

- `name`
- `boundary_conditions`
- `discretization`
- `f_out`

Example:

```yaml
load:
  solver_mechanical: spectral_basic
  cycles: 100
  steps:
    - name: tension
      boundary_conditions:
        mechanical:
          dot_F:
            - [0.00025, 0, 0]
            - [0, x, 0]
            - [0, 0, x]
          P:
            - [x, x, x]
            - [x, 0, x]
            - [x, x, 0]
      discretization:
        t: 52.0
        N: 5
      f_out: 100
```

This format supports arbitrary substep counts per cycle, as long as the DAMASK loadcase keys remain valid.

## `postprocess`

Controls plotting only.

Recommended fields:

- `font_family`
- `slice_axis`: one of `x`, `y`, `z`
- `loading_direction_label`
- `hysteresis`

Example:

```yaml
postprocess:
  font_family: Arial
  slice_axis: y
  loading_direction_label: "[111]"
  hysteresis:
    strain_source: F
    stress_source: P
    component: [0, 0]
    strain_measure: engineering
    stress_unit: MPa
```

`slice_axis: y` means a mid-thickness `XZ` raw-cell map.
