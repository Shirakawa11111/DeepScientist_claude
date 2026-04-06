#!/usr/bin/env python3
from __future__ import annotations

import csv
import json
import re
from pathlib import Path
from typing import Any

import damask
import damask.grid_filters as grid_filters
import matplotlib
import matplotlib.colors as mcolors
import numpy as np
import yaml

matplotlib.use("Agg")
import matplotlib.pyplot as plt

DIRECTION_VECTORS = {
    "rd": np.array([1.0, 0.0, 0.0]),
    "td": np.array([0.0, 1.0, 0.0]),
    "nd": np.array([0.0, 0.0, 1.0]),
}

DIRECTION_LABELS = {
    "rd": "RD [100]",
    "td": "TD [010]",
    "nd": "ND [001]",
}

IPF_CORNER_COLORS = {
    "<001>": np.array([1.00, 0.10, 0.10], dtype=float),
    "<101>": np.array([0.08, 0.92, 0.08], dtype=float),
    "<111>": np.array([0.12, 0.42, 1.00], dtype=float),
}

REQUIRED_MECHANICAL_OUTPUTS = ["F", "P", "F_p", "O"]
REQUIRED_PLASTIC_OUTPUTS = ["xi_sl", "gamma_sl"]


def parse_specimen_size_um(text: str) -> tuple[float, float, float]:
    cleaned = (
        text.replace("um", "")
        .replace("UM", "")
        .replace("u m", "")
        .replace("*", "x")
        .replace("X", "x")
        .strip()
    )
    parts = [p for p in re.split(r"[x,\s]+", cleaned) if p]
    if len(parts) != 3:
        raise ValueError(f"Invalid specimen size '{text}', expected 3 values")
    values = tuple(float(p) for p in parts)
    if any(v <= 0.0 for v in values):
        raise ValueError("specimen size values must be > 0")
    return values


def specimen_size_text(specimen_size_um: tuple[float, float, float]) -> str:
    sx, sy, sz = specimen_size_um
    return f"{sx:g} x {sy:g} x {sz:g} um"


def apply_plot_style(font_family: str) -> None:
    matplotlib.rcParams["font.family"] = "sans-serif"
    matplotlib.rcParams["font.sans-serif"] = [
        font_family,
        "Arial",
        "Liberation Sans",
        "DejaVu Sans",
    ]
    matplotlib.rcParams["axes.unicode_minus"] = False


def normalize_increment_name(result: damask.Result, increment_arg: str | None) -> str:
    if increment_arg is None:
        return result.increments[-1]
    if increment_arg in result.increments:
        return increment_arg
    if increment_arg.isdigit():
        candidate = f"increment_{int(increment_arg)}"
        if candidate in result.increments:
            return candidate
    raise ValueError(f"Increment '{increment_arg}' not found in result file")


def increment_token(name: str) -> str:
    match = re.search(r"(\d+)$", name)
    return str(int(match.group(1))) if match else name


def format_direction_label(vec: list[int] | tuple[int, int, int] | np.ndarray) -> str:
    arr = [int(v) for v in vec]
    return "[" + " ".join(str(v) for v in arr) + "]"


def _normalize(v: np.ndarray) -> np.ndarray:
    v = np.asarray(v, dtype=float)
    n = np.linalg.norm(v)
    if n <= 0.0:
        raise ValueError("zero-length vector is not allowed")
    return v / n


def _merge_unique(base: list[str], required: list[str]) -> list[str]:
    merged = list(base)
    for item in required:
        if item not in merged:
            merged.append(item)
    return merged


def _quat_normalize(quat: np.ndarray) -> np.ndarray:
    quat = np.asarray(quat, dtype=float)
    if quat.ndim == 1:
        quat = quat[None, :]
    norm = np.linalg.norm(quat, axis=1, keepdims=True)
    if np.any(norm <= 0.0):
        raise ValueError("zero-length quaternion is not allowed")
    return quat / norm


def _quat_multiply(lhs: np.ndarray, rhs: np.ndarray) -> np.ndarray:
    lhs = np.asarray(lhs, dtype=float)
    rhs = np.asarray(rhs, dtype=float)
    if lhs.ndim == 1:
        lhs = lhs[None, :]
    if rhs.ndim == 1:
        rhs = rhs[None, :]
    if lhs.shape[-1] != 4 or rhs.shape[-1] != 4:
        raise ValueError("quaternion inputs must have shape (..., 4)")
    if lhs.shape[0] == 1 and rhs.shape[0] > 1:
        lhs = np.broadcast_to(lhs, rhs.shape)
    elif rhs.shape[0] == 1 and lhs.shape[0] > 1:
        rhs = np.broadcast_to(rhs, lhs.shape)
    elif lhs.shape != rhs.shape:
        raise ValueError("quaternion inputs must be broadcastable along the material axis")

    w1, x1, y1, z1 = lhs.T
    w2, x2, y2, z2 = rhs.T
    return np.column_stack(
        [
            w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2,
            w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2,
            w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
            w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2,
        ]
    )


def _normalize_material_grid(cells: list[int] | tuple[int, int, int], material_grid: Any) -> list[int]:
    if material_grid is None:
        return [1, 1, 1]
    grid = [int(v) for v in material_grid]
    if len(grid) != 3:
        raise ValueError("orientation.perturbation.material_grid must have 3 values")
    if any(v < 1 for v in grid):
        raise ValueError("orientation.perturbation.material_grid values must be >= 1")
    if any(g > c for g, c in zip(grid, cells)):
        raise ValueError("orientation.perturbation.material_grid cannot exceed geometry.cells")
    return grid


def build_orientation_material_field(
    base_quat: np.ndarray,
    cells: list[int] | tuple[int, int, int],
    perturbation_cfg: dict[str, Any] | None,
) -> tuple[np.ndarray, np.ndarray, dict[str, Any]]:
    base_quat = _quat_normalize(np.asarray(base_quat, dtype=float))[0]
    resolved_cfg = dict(perturbation_cfg or {})
    enabled = bool(resolved_cfg.get("enabled", False))
    material_grid = _normalize_material_grid(cells, resolved_cfg.get("material_grid"))
    frame = str(resolved_cfg.get("frame", "sample")).lower()
    if frame not in {"sample", "crystal"}:
        raise ValueError("orientation.perturbation.frame must be 'sample' or 'crystal'")
    distribution = str(resolved_cfg.get("distribution", "gaussian_axis_angle")).lower()
    if distribution != "gaussian_axis_angle":
        raise ValueError("orientation.perturbation.distribution must be 'gaussian_axis_angle'")

    nx, ny, nz = [int(v) for v in cells]
    mx, my, mz = material_grid
    ix = (np.arange(nx, dtype=int) * mx) // nx
    iy = (np.arange(ny, dtype=int) * my) // ny
    iz = (np.arange(nz, dtype=int) * mz) // nz
    material_ids = ix[:, None, None] + mx * (iy[None, :, None] + my * iz[None, None, :])

    material_count = int(mx * my * mz)
    stddev_deg = float(resolved_cfg.get("stddev_deg", 0.0))
    if stddev_deg < 0.0:
        raise ValueError("orientation.perturbation.stddev_deg must be >= 0")
    max_angle_deg = resolved_cfg.get("max_angle_deg")
    if max_angle_deg is not None:
        max_angle_deg = float(max_angle_deg)
        if max_angle_deg < 0.0:
            raise ValueError("orientation.perturbation.max_angle_deg must be >= 0")
    seed = int(resolved_cfg.get("seed", 0))

    if not enabled or material_count == 1:
        quats = np.broadcast_to(base_quat, (material_count, 4)).copy()
    else:
        rng = np.random.default_rng(seed)
        axes = rng.normal(size=(material_count, 3))
        norms = np.linalg.norm(axes, axis=1, keepdims=True)
        while np.any(norms <= 1.0e-12):
            zero_mask = (norms[:, 0] <= 1.0e-12)
            axes[zero_mask] = rng.normal(size=(int(np.count_nonzero(zero_mask)), 3))
            norms = np.linalg.norm(axes, axis=1, keepdims=True)
        axes = axes / norms

        signed_angles_deg = rng.normal(loc=0.0, scale=stddev_deg, size=material_count)
        if max_angle_deg is not None:
            signed_angles_deg = np.clip(signed_angles_deg, -max_angle_deg, max_angle_deg)

        axis_sign = np.sign(signed_angles_deg)[:, None]
        axes = axes * np.where(axis_sign == 0.0, 1.0, axis_sign)
        half_angle = 0.5 * np.deg2rad(np.abs(signed_angles_deg))
        delta_quats = np.column_stack([np.cos(half_angle), axes * np.sin(half_angle)[:, None]])
        if frame == "sample":
            quats = _quat_multiply(delta_quats, base_quat)
        else:
            quats = _quat_multiply(base_quat, delta_quats)
        quats = _quat_normalize(quats)

    resolved = {
        "enabled": enabled,
        "distribution": distribution,
        "frame": frame,
        "material_grid": material_grid,
        "material_count": material_count,
        "stddev_deg": stddev_deg,
        "seed": seed,
    }
    if max_angle_deg is not None:
        resolved["max_angle_deg"] = max_angle_deg
    return material_ids.astype(int), quats.astype(float), resolved


def _sample_axes_rotation(lattice: str, sample_axes_crystal: dict[str, Any]) -> tuple[np.ndarray, dict[str, list[float]]]:
    crystal = damask.Crystal(lattice=lattice)
    provided: dict[str, np.ndarray] = {}
    for axis in ["RD", "TD", "ND"]:
        if axis in sample_axes_crystal and sample_axes_crystal[axis] is not None:
            provided[axis] = _normalize(crystal.to_frame(uvw=np.asarray(sample_axes_crystal[axis], dtype=float)))

    if len(provided) < 2:
        raise ValueError("orientation.sample_axes_crystal must define at least two of RD, TD, ND")

    rd = provided.get("RD")
    td = provided.get("TD")
    nd = provided.get("ND")

    if rd is None:
        rd = _normalize(np.cross(td, nd))
    if td is None:
        td = _normalize(np.cross(nd, rd))
    if nd is None:
        nd = _normalize(np.cross(rd, td))

    if np.linalg.norm(np.cross(rd, td)) <= 1.0e-10:
        raise ValueError("RD and TD crystal directions are collinear")

    nd_calc = _normalize(np.cross(rd, td))
    if np.dot(nd_calc, nd) < 0.0:
        nd_calc *= -1.0
    nd = nd_calc
    td = _normalize(np.cross(nd, rd))

    R = np.column_stack([rd, td, nd])
    if np.linalg.det(R) <= 0.0:
        raise ValueError("orientation basis is left-handed or singular")

    derived = {
        "RD": rd.tolist(),
        "TD": td.tolist(),
        "ND": nd.tolist(),
    }
    quat = damask.Rotation.from_matrix(R).as_quaternion().tolist()
    return np.asarray(quat, dtype=float), derived


def load_yaml(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def save_yaml(path: Path, data: dict[str, Any]) -> None:
    with path.open("w", encoding="utf-8") as f:
        yaml.safe_dump(data, f, sort_keys=False, allow_unicode=False)


def discover_case_files(case_dir: Path) -> dict[str, Path]:
    h5_candidates = [
        p for p in case_dir.glob("*.hdf5") if p.is_file() and not p.name.endswith("_restart.hdf5")
    ]
    if not h5_candidates:
        raise FileNotFoundError(f"No .hdf5 result file found in {case_dir}")
    h5 = sorted(h5_candidates, key=lambda p: (p.stat().st_size, p.stat().st_mtime), reverse=True)[0]
    geometry = case_dir / "geometry.vti"
    material = case_dir / "material.yaml"
    config = case_dir / "case_config.yaml"
    manifest = case_dir / "case_manifest.json"
    if not geometry.exists():
        raise FileNotFoundError(f"Missing geometry.vti in {case_dir}")
    if not material.exists():
        raise FileNotFoundError(f"Missing material.yaml in {case_dir}")
    return {
        "hdf5": h5,
        "geometry": geometry,
        "material": material,
        "config": config,
        "manifest": manifest,
        "jobname": Path(h5).stem,
    }


def infer_lattice(material_path: Path | None) -> str:
    if material_path is None or not material_path.exists():
        return "cF"
    cfg = damask.ConfigMaterial.load(str(material_path))
    phases = cfg.get("phase", {})
    if not phases:
        return "cF"
    first_phase = next(iter(phases))
    return phases[first_phase].get("lattice", "cF")


def enhance_ipf_rgb(rgb_flat: np.ndarray) -> np.ndarray:
    rgb = np.clip(rgb_flat, 0.0, 1.0)
    hsv = mcolors.rgb_to_hsv(rgb)
    hsv[..., 1] = np.clip(hsv[..., 1] * 1.45, 0.0, 1.0)
    hsv[..., 2] = np.clip(np.power(hsv[..., 2], 0.85) * 1.08, 0.0, 1.0)
    vivid = mcolors.hsv_to_rgb(hsv)
    maxc = np.max(vivid, axis=1, keepdims=True)
    vivid = np.where(maxc > 1.0e-12, vivid / maxc, vivid)
    return np.clip(vivid, 0.0, 1.0)


def _barycentric_weights(
    x: np.ndarray,
    y: np.ndarray,
    v1: np.ndarray,
    v2: np.ndarray,
    v3: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    denom = (v2[1] - v3[1]) * (v1[0] - v3[0]) + (v3[0] - v2[0]) * (v1[1] - v3[1])
    if np.isclose(denom, 0.0):
        raise ValueError("Degenerate triangle for IPF reference")
    w1 = ((v2[1] - v3[1]) * (x - v3[0]) + (v3[0] - v2[0]) * (y - v3[1])) / denom
    w2 = ((v3[1] - v1[1]) * (x - v3[0]) + (v1[0] - v3[0]) * (y - v3[1])) / denom
    w3 = 1.0 - w1 - w2
    return w1, w2, w3


def add_ipf_triangle_reference(tri_ax: plt.Axes, direction_key: str) -> None:
    tri_ax.set_aspect("equal")
    tri_ax.axis("off")
    h = np.sqrt(3.0) / 2.0
    v1 = np.array([0.08, 0.10])
    v2 = np.array([0.92, 0.10])
    v3 = np.array([0.50, 0.10 + 0.84 * h])
    n = 240
    xs = np.linspace(0.0, 1.0, n)
    ys = np.linspace(0.0, 1.0, n)
    xx, yy = np.meshgrid(xs, ys)
    w1, w2, w3 = _barycentric_weights(xx, yy, v1, v2, v3)
    mask = (w1 >= 0.0) & (w2 >= 0.0) & (w3 >= 0.0)
    c1 = IPF_CORNER_COLORS["<001>"]
    c2 = IPF_CORNER_COLORS["<101>"]
    c3 = IPF_CORNER_COLORS["<111>"]
    rgb = np.zeros((n, n, 3), dtype=float)
    rgb[..., 0] = w1 * c1[0] + w2 * c2[0] + w3 * c3[0]
    rgb[..., 1] = w1 * c1[1] + w2 * c2[1] + w3 * c3[1]
    rgb[..., 2] = w1 * c1[2] + w2 * c2[2] + w3 * c3[2]
    rgb = np.clip(rgb, 0.0, 1.0)
    alpha = np.where(mask, 1.0, 0.0)
    rgba = np.dstack([rgb, alpha])
    tri_ax.imshow(rgba, origin="lower", extent=(0.0, 1.0, 0.0, 1.0), interpolation="nearest")
    tri_ax.plot([v1[0], v2[0], v3[0], v1[0]], [v1[1], v2[1], v3[1], v1[1]], color="black", linewidth=0.8)
    tri_ax.text(v1[0] - 0.02, v1[1] - 0.05, "<001>", ha="right", va="top", fontsize=9)
    tri_ax.text(v2[0] + 0.02, v2[1] - 0.05, "<101>", ha="left", va="top", fontsize=9)
    tri_ax.text(v3[0], v3[1] + 0.04, "<111>", ha="center", va="bottom", fontsize=9)
    tri_ax.text(0.5, 0.98, f"IPF key: {DIRECTION_LABELS[direction_key]}", ha="center", va="top", fontsize=10)


def load_initial_grain_orientations(material_path: Path, lattice: str) -> damask.Orientation:
    cfg = damask.ConfigMaterial.load(str(material_path))
    mats = cfg.get("material", [])
    if not mats:
        raise ValueError("material.yaml has no material entries")
    quats = []
    for i, mat in enumerate(mats):
        constituents = mat.get("constituents", [])
        if not constituents:
            raise ValueError(f"material[{i}] has no constituents")
        quat = constituents[0].get("O")
        if quat is None or len(quat) != 4:
            raise ValueError(f"material[{i}] has invalid quaternion O")
        quats.append(quat)
    return damask.Orientation.from_quaternion(q=np.asarray(quats, dtype=float), lattice=lattice)


def load_grain_ids(geometry_path: Path, cells: tuple[int, int, int]) -> np.ndarray:
    vtk = damask.VTK.load(str(geometry_path))
    grain_id = vtk.get("material").flatten().astype(np.int64)
    expected = int(np.prod(cells))
    if grain_id.size != expected:
        raise ValueError(f"geometry material size mismatch: {grain_id.size} != {expected}")
    return grain_id


def disorientation_angle_deg(a: damask.Orientation, b: damask.Orientation) -> np.ndarray:
    ang_rad = a.disorientation(b).as_axis_angle()[..., 3]
    return np.rad2deg(ang_rad)


def _disorientation_chunked_vs_ref(ori: damask.Orientation, idx: np.ndarray, ref: damask.Orientation, chunk: int) -> np.ndarray:
    n = idx.size
    out = np.empty(n, dtype=np.float32)
    for start in range(0, n, chunk):
        end = min(start + chunk, n)
        out[start:end] = disorientation_angle_deg(ori[idx[start:end]], ref).astype(np.float32)
    return out


def compute_grod(result: damask.Result, geometry_path: Path, material_path: Path, increment: str, chunk: int = 2000) -> np.ndarray:
    lattice = infer_lattice(material_path)
    cells = tuple(int(v) for v in result.cells)
    init_grain_ori = load_initial_grain_orientations(material_path, lattice)
    grain_id = load_grain_ids(geometry_path, cells)
    grain_indices = {int(g): np.flatnonzero(grain_id == g) for g in np.unique(grain_id)}
    q = result.view(increments=increment).get(output="O")
    ori = damask.Orientation.from_quaternion(q=q, lattice=lattice)
    grod = np.empty(grain_id.size, dtype=np.float32)
    for grain, idx in grain_indices.items():
        grod[idx] = _disorientation_chunked_vs_ref(ori, idx, init_grain_ori[grain], chunk)
    return grod


def load_fp_flat(result: damask.Result, increment: str) -> np.ndarray:
    fp = np.asarray(result.view(increments=increment).get(output="F_p"), dtype=np.float64)
    if fp.ndim != 3 or fp.shape[1:] != (3, 3):
        raise ValueError(f"unexpected F_p shape at {increment}: {fp.shape}")
    return fp


def curl_tensor_flat(f_flat: np.ndarray, cells: tuple[int, int, int], size: np.ndarray) -> np.ndarray:
    f_unravel = grid_filters.unravel(f_flat, cells)
    c_unravel = grid_filters.curl(size, f_unravel)
    return np.asarray(grid_filters.ravel(c_unravel), dtype=np.float64)


def compute_scalar_from_increment(
    result: damask.Result,
    increment: str,
    cells: tuple[int, int, int],
    size: np.ndarray,
    scalar_mode: str,
    eps: float,
    fp_ref_inv: np.ndarray | None,
    to_rho: bool,
    burgers: float,
) -> np.ndarray:
    fp = load_fp_flat(result, increment)
    f_eff = fp if fp_ref_inv is None else np.matmul(fp, fp_ref_inv)
    curl_eff = curl_tensor_flat(f_eff, cells=cells, size=size)
    if scalar_mode == "kappa_norm":
        scalar = np.linalg.norm(curl_eff.reshape(curl_eff.shape[0], 9), axis=1)
    else:
        det_f = np.linalg.det(f_eff)
        valid = np.isfinite(det_f) & (np.abs(det_f) > eps)
        inv_f = np.empty_like(f_eff)
        inv_f[:] = np.nan
        inv_f[valid] = np.linalg.inv(f_eff[valid])
        alpha = np.matmul(curl_eff, inv_f)
        scalar = np.linalg.norm(alpha.reshape(alpha.shape[0], 9), axis=1)
    if to_rho:
        scalar = scalar / burgers
    return scalar.astype(np.float64)


def compute_gnd_rho(result: damask.Result, increment: str, reference_increment: str, scalar_mode: str = "alpha_norm", eps: float = 1.0e-12, burgers: float = 2.556e-10) -> np.ndarray:
    cells = tuple(int(v) for v in result.cells)
    size = np.asarray(result.size, dtype=np.float64)
    fp_ref = load_fp_flat(result, reference_increment)
    det_ref = np.linalg.det(fp_ref)
    valid_ref = np.isfinite(det_ref) & (np.abs(det_ref) > eps)
    if not np.all(valid_ref):
        raise ValueError("reference F_p has singular voxels")
    return compute_scalar_from_increment(
        result=result,
        increment=increment,
        cells=cells,
        size=size,
        scalar_mode=scalar_mode,
        eps=eps,
        fp_ref_inv=np.linalg.inv(fp_ref),
        to_rho=True,
        burgers=burgers,
    )


def slice_info(axis: str) -> dict[str, Any]:
    table = {
        "x": {"name": "YZ", "xlabel": "Y (um)", "ylabel": "Z (um)"},
        "y": {"name": "XZ", "xlabel": "X (um)", "ylabel": "Z (um)"},
        "z": {"name": "XY", "xlabel": "X (um)", "ylabel": "Y (um)"},
    }
    if axis not in table:
        raise ValueError("slice_axis must be one of x, y, z")
    return table[axis]


def extract_slice(values_zyx: np.ndarray, size_um: tuple[float, float, float], axis: str, index: int | None = None) -> tuple[np.ndarray, tuple[float, float, float, float]]:
    sx, sy, sz = size_um
    nz, ny, nx = values_zyx.shape[:3]
    if axis == "y":
        iy = ny // 2 if index is None else index
        return values_zyx[:, iy, ...], (0.0, sx, 0.0, sz)
    if axis == "x":
        ix = nx // 2 if index is None else index
        return values_zyx[:, :, ix, ...], (0.0, sy, 0.0, sz)
    iz = nz // 2 if index is None else index
    return values_zyx[iz, :, ...], (0.0, sx, 0.0, sy)


def make_case_id(case_name: str, cells: list[int], cycles: int, stamp: str) -> str:
    return f"{case_name}_v{cells[0]}x{cells[1]}x{cells[2]}_c{cycles}_{stamp}"


def write_manifest(path: Path, manifest: dict[str, Any]) -> None:
    path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def write_csv(path: Path, rows: list[list[Any]], header: list[str]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)
