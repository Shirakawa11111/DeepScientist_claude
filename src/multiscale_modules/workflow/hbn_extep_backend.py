from __future__ import annotations

import json
import hashlib
import math
import os
import re
import shutil
import subprocess
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Mapping, Sequence

import numpy as np

from rw_lab.lammps_data import Atom, AtomType, LammpsData, SimBox
from testing.tensile.tensile_analysis import TensileAnalyzer


@dataclass(frozen=True)
class HBNExTePBackendSettings:
    b_n_bond_length: float = 1.446
    cell_numbers: tuple[int, int] = (30, 30)
    box_buffer_xy: float = 5.0
    z_half_span: float = 20.0
    geometry_builder: str = "true_hbn_supercell_builder"
    match_graphene_reference_extent: bool = False
    graphene_reference_data: str = "src/pristine_graphene_reference/graphene_minimized.data"
    random_seed: int = 42
    edge_width: float = 5.0
    tensile_protocol: str = "dynamic_grip_pull"
    tensile_temperature_k: float = 5.0
    tensile_timestep_ps: float = 0.001
    tensile_erate: float = 0.0002
    tensile_pre_relax_steps: int = 10000
    tensile_pre_pull_equil_steps: int = 5000
    tensile_steps: int = 1000000
    tensile_total_strain: float = 0.20
    tensile_quasistatic_increments: int = 400
    thickness_angstrom: float = 3.33
    lammps_executable: str = ""
    mpi_ranks: int = 1
    omp_threads: int = 1
    use_omp_package: bool = False
    require_bn_extep: bool = True
    use_xpfc_poc: bool = False
    xpfc_output_subdir: str = "xpfc_poc"
    xpfc_structure_filename: str = "hbn_reconstructed_from_xpfc.data"
    xpfc_simulation_overrides: dict | None = None


_PRISTINE_REFERENCE_CACHE: Dict[str, Dict[str, float | int | str | bool]] = {}


def _project_root() -> Path:
    return Path(__file__).resolve().parents[3]


def _canonical_bn_extep() -> Path:
    return _project_root() / "src" / "lammps_scripts" / "BN.extep"


def _find_lammps_executable(explicit: str = "") -> str:
    if explicit:
        return explicit
    for candidate in ("lmp_serial", "lmp_mpi", "lmp"):
        resolved = shutil.which(candidate)
        if resolved:
            return resolved
    raise FileNotFoundError("No LAMMPS executable found (checked lmp_serial, lmp_mpi, lmp)")


def _sanitize_extep_text(text: str) -> str:
    """
    Normalize Fortran-style floating-point exponents (d/D) to e/E.

    Some distributed BN.extep copies use literals like `0.0d0`, while the local
    LAMMPS ExTeP parser expects standard `e` notation.
    """
    return re.sub(r"(?<=[\d.])[dD](?=[+-]?\d)", "e", text)


def _write_sanitized_bn_extep(case_dir: Path, source_file: Path) -> Path:
    target_file = case_dir / "BN.extep"
    sanitized = _sanitize_extep_text(
        source_file.read_text(encoding="utf-8", errors="ignore")
    )
    target_file.write_text(sanitized, encoding="utf-8")
    return target_file


def _largest_remainder_counts(total: int, fractions: Mapping[str, float]) -> Dict[str, int]:
    if total <= 0:
        return {key: 0 for key in fractions}

    normalized = dict(fractions)
    raw = {key: normalized[key] * total for key in normalized}
    counts = {key: int(math.floor(value)) for key, value in raw.items()}
    remainder = total - sum(counts.values())
    ranked = sorted(
        normalized.keys(),
        key=lambda key: raw[key] - counts[key],
        reverse=True,
    )
    for key in ranked[:remainder]:
        counts[key] += 1
    return counts


def _read_lammps_atomic_coords(data_file: Path) -> np.ndarray:
    atoms: List[tuple[float, float, float]] = []
    in_atoms = False
    for line in data_file.read_text(encoding="utf-8", errors="ignore").splitlines():
        stripped = line.strip()
        if stripped.startswith("Atoms"):
            in_atoms = True
            continue
        if not in_atoms or not stripped:
            continue
        if stripped.startswith("Velocities") or stripped.startswith("Bonds"):
            break
        parts = stripped.split()
        if len(parts) >= 5:
            try:
                atoms.append((float(parts[2]), float(parts[3]), float(parts[4])))
            except ValueError:
                continue
    if not atoms:
        raise ValueError(f"Failed to parse atomic coordinates from {data_file}")
    return np.asarray(atoms, dtype=float)


def _reference_graphene_extent(reference_file: Path) -> tuple[float, float] | None:
    if not reference_file.exists():
        return None
    coords = _read_lammps_atomic_coords(reference_file)
    x_extent = float(coords[:, 0].max() - coords[:, 0].min())
    y_extent = float(coords[:, 1].max() - coords[:, 1].min())
    return x_extent, y_extent


def _rotation_matrix_2d(angle_degrees: float) -> np.ndarray:
    theta = math.radians(float(angle_degrees))
    return np.asarray(
        [
            [math.cos(theta), -math.sin(theta)],
            [math.sin(theta), math.cos(theta)],
        ],
        dtype=float,
    )


def _count_low_coord_atoms(
    positions: np.ndarray,
    atom_types: np.ndarray,
    *,
    cutoff: float,
) -> dict[str, int]:
    degrees = _hetero_neighbor_degrees(positions, atom_types, cutoff=cutoff)
    return {
        "degree_lt_2": int(np.sum(degrees < 2)),
        "degree_1": int(np.sum(degrees == 1)),
        "degree_2": int(np.sum(degrees == 2)),
        "degree_3": int(np.sum(degrees == 3)),
    }


def _build_true_hbn_supercell_builder(
    *,
    b_n_bond_length: float,
    cell_numbers: tuple[int, int],
) -> tuple[np.ndarray, np.ndarray, dict[str, float]]:
    """
    Build a true h-BN finite strip from an h-BN supercell, rather than reusing
    the graphene geometry template.

    Construction strategy:
    - start from the exact h-BN honeycomb primitive lattice
    - rotate into an armchair-like tensile orientation
    - crop a rectangular specimen whose extent is controlled by `cell_numbers`
    - remove only pathological degree<2 atoms introduced by the crop
    """
    nx, ny = cell_numbers
    if nx <= 0 or ny <= 0:
        raise ValueError(f"cell_numbers must be positive, got {cell_numbers}")

    a_bn = float(b_n_bond_length)
    lattice_constant = math.sqrt(3.0) * a_bn

    primitive_a1 = np.array([math.sqrt(3.0) * a_bn, 0.0, 0.0], dtype=float)
    primitive_a2 = np.array([0.5 * math.sqrt(3.0) * a_bn, 1.5 * a_bn, 0.0], dtype=float)
    basis = [
        (np.array([0.0, 0.0, 0.0], dtype=float), 1),
        (np.array([0.5 * math.sqrt(3.0) * a_bn, 0.5 * a_bn, 0.0], dtype=float), 2),
    ]

    target_lx = 3.0 * a_bn * nx
    target_ly = math.sqrt(3.0) * a_bn * ny

    # Generate a larger pristine supercell, then crop a clean finite strip.
    pad = max(nx, ny) + 4
    coords: list[np.ndarray] = []
    types: list[int] = []
    for i in range(-pad, nx + pad):
        for j in range(-pad, ny + pad):
            origin = i * primitive_a1 + j * primitive_a2
            for basis_atom, atom_type in basis:
                coords.append(origin + basis_atom)
                types.append(int(atom_type))

    positions = np.asarray(coords, dtype=float)
    atom_types = np.asarray(types, dtype=int)

    # Rotate so the left/right tensile edges are armchair-like rather than the
    # old graphene-template inherited boundary chain.
    rotation = _rotation_matrix_2d(90.0)
    positions[:, :2] = positions[:, :2] @ rotation.T

    x_center = 0.5 * float(positions[:, 0].min() + positions[:, 0].max())
    y_center = 0.5 * float(positions[:, 1].min() + positions[:, 1].max())
    x_lo = x_center - 0.5 * target_lx
    x_hi = x_center + 0.5 * target_lx
    y_lo = y_center - 0.5 * target_ly
    y_hi = y_center + 0.5 * target_ly
    crop_mask = (
        (positions[:, 0] >= x_lo)
        & (positions[:, 0] < x_hi)
        & (positions[:, 1] >= y_lo)
        & (positions[:, 1] < y_hi)
    )
    positions = positions[crop_mask].copy()
    atom_types = atom_types[crop_mask].copy()
    positions[:, 0] -= positions[:, 0].min()
    positions[:, 1] -= positions[:, 1].min()

    cutoff = 1.2 * a_bn
    low_coord_before = _count_low_coord_atoms(positions, atom_types, cutoff=cutoff)
    positions, atom_types, trim_meta = _trim_dangling_edge_atoms(
        positions,
        atom_types,
        cutoff=cutoff,
    )
    low_coord_after = _count_low_coord_atoms(positions, atom_types, cutoff=cutoff)

    metadata = {
        "geometry_source": "true_hbn_supercell_builder",
        "base_b_n_bond_length": float(a_bn),
        "effective_b_n_bond_length": float(a_bn),
        "lattice_constant": float(lattice_constant),
        "cell_numbers_x": int(nx),
        "cell_numbers_y": int(ny),
        "rotation_degrees": 90.0,
        "scale_factor_to_graphene_extent": 1.0,
        "initial_atom_count": int(np.sum(crop_mask)),
        "trimmed_atom_count": int(len(atom_types)),
        "trimmed_dangling_atoms": int(trim_meta["atoms_removed"]),
        "dangling_trim_rounds": int(trim_meta["trim_rounds"]),
        "raw_x_extent": float(positions[:, 0].max() - positions[:, 0].min()),
        "raw_y_extent": float(positions[:, 1].max() - positions[:, 1].min()),
        "target_x_extent": float(target_lx),
        "target_y_extent": float(target_ly),
        "low_coord_before_degree_lt_2": int(low_coord_before["degree_lt_2"]),
        "low_coord_before_degree_1": int(low_coord_before["degree_1"]),
        "low_coord_after_degree_lt_2": int(low_coord_after["degree_lt_2"]),
        "low_coord_after_degree_1": int(low_coord_after["degree_1"]),
    }
    return positions, atom_types, metadata


def _build_pairs_with_cutoff(
    positions: np.ndarray,
    cutoff: float,
) -> List[tuple[int, int]]:
    pairs: List[tuple[int, int]] = []
    for i in range(len(positions)):
        for j in range(i + 1, len(positions)):
            dist = float(np.linalg.norm(positions[i, :2] - positions[j, :2]))
            if dist <= cutoff:
                pairs.append((i, j))
    return pairs


def _hetero_neighbor_degrees(
    positions: np.ndarray,
    atom_types: np.ndarray,
    *,
    cutoff: float,
) -> np.ndarray:
    degrees = np.zeros(len(positions), dtype=int)
    for atom_a, atom_b in _build_neighbor_pairs(positions, atom_types, cutoff=cutoff):
        degrees[atom_a] += 1
        degrees[atom_b] += 1
    return degrees


def _trim_dangling_edge_atoms(
    positions: np.ndarray,
    atom_types: np.ndarray,
    *,
    cutoff: float,
) -> tuple[np.ndarray, np.ndarray, dict[str, int]]:
    trimmed_positions = positions.copy()
    trimmed_types = atom_types.copy()
    trim_rounds = 0
    removed_total = 0

    while len(trimmed_positions) > 0:
        degrees = _hetero_neighbor_degrees(trimmed_positions, trimmed_types, cutoff=cutoff)
        keep_mask = degrees >= 2
        removed_now = int((~keep_mask).sum())
        if removed_now == 0:
            break
        trimmed_positions = trimmed_positions[keep_mask].copy()
        trimmed_types = trimmed_types[keep_mask].copy()
        trimmed_positions[:, 0] -= trimmed_positions[:, 0].min()
        trimmed_positions[:, 1] -= trimmed_positions[:, 1].min()
        removed_total += removed_now
        trim_rounds += 1

    metadata = {
        "trim_rounds": int(trim_rounds),
        "atoms_removed": int(removed_total),
        "final_atom_count": int(len(trimmed_positions)),
    }
    return trimmed_positions, trimmed_types, metadata


def _assign_bipartite_bn_types_from_graphene_template(
    positions: np.ndarray,
    *,
    cutoff: float,
) -> tuple[np.ndarray, float, dict[str, float]]:
    bond_pairs = _build_pairs_with_cutoff(positions, cutoff=cutoff)
    adjacency: List[List[int]] = [[] for _ in range(len(positions))]
    bond_lengths: List[float] = []
    for atom_a, atom_b in bond_pairs:
        adjacency[atom_a].append(atom_b)
        adjacency[atom_b].append(atom_a)
        bond_lengths.append(float(np.linalg.norm(positions[atom_a, :2] - positions[atom_b, :2])))

    colors = -np.ones(len(positions), dtype=int)
    for start_idx in range(len(positions)):
        if colors[start_idx] != -1:
            continue
        colors[start_idx] = 0
        queue = [start_idx]
        while queue:
            current = queue.pop(0)
            for neighbor in adjacency[current]:
                if colors[neighbor] == -1:
                    colors[neighbor] = 1 - colors[current]
                    queue.append(neighbor)
                elif colors[neighbor] == colors[current]:
                    raise ValueError("Graphene template connectivity is not bipartite; cannot assign h-BN sublattices")

    atom_types = np.where(colors == 0, 1, 2).astype(int)
    metadata = {
        "template_bond_pairs": float(len(bond_pairs)),
        "template_mean_bond_length": float(np.mean(bond_lengths)) if bond_lengths else 0.0,
    }
    return atom_types, metadata["template_mean_bond_length"], metadata


def _build_hbn_armchair_specimen_from_graphene_template(
    *,
    graphene_reference_data: Path,
    b_n_bond_length: float,
    match_graphene_reference_extent: bool,
) -> tuple[np.ndarray, np.ndarray, dict[str, float]]:
    if not graphene_reference_data.exists():
        raise FileNotFoundError(f"Graphene reference specimen not found: {graphene_reference_data}")

    positions = _read_lammps_atomic_coords(graphene_reference_data)
    positions[:, 0] -= positions[:, 0].min()
    positions[:, 1] -= positions[:, 1].min()

    atom_types, template_bond_length, template_meta = _assign_bipartite_bn_types_from_graphene_template(
        positions,
        cutoff=1.8,
    )

    if template_bond_length <= 0.0:
        raise ValueError("Failed to infer graphene template bond length")

    scale_factor = 1.0
    if not match_graphene_reference_extent:
        scale_factor = float(b_n_bond_length) / float(template_bond_length)
        positions[:, :2] *= scale_factor

    metadata = {
        "geometry_source": "graphene_reference_template",
        "base_b_n_bond_length": float(b_n_bond_length),
        "effective_b_n_bond_length": float(template_bond_length * scale_factor),
        "scale_factor_to_graphene_extent": float(scale_factor),
        "initial_atom_count": int(len(atom_types)),
        "trimmed_atom_count": int(len(atom_types)),
        "trimmed_dangling_atoms": 0,
        "dangling_trim_rounds": 0,
        "raw_x_extent": float(positions[:, 0].max() - positions[:, 0].min()),
        "raw_y_extent": float(positions[:, 1].max() - positions[:, 1].min()),
        **template_meta,
    }
    return positions, atom_types, metadata


def _build_hbn_rectangular_monolayer(
    *,
    b_n_bond_length: float,
    cell_numbers: tuple[int, int],
    graphene_reference_data: Path,
    match_graphene_reference_extent: bool,
) -> tuple[np.ndarray, np.ndarray, dict[str, float]]:
    nx, ny = cell_numbers
    a = float(b_n_bond_length)
    a1 = np.array([3.0 * a, 0.0, 0.0])
    a2 = np.array([0.0, math.sqrt(3.0) * a, 0.0])
    basis = np.array(
        [
            [0.0, 0.0, 0.0],
            [1.0 * a, 0.0, 0.0],
            [1.5 * a, 0.5 * math.sqrt(3.0) * a, 0.0],
            [2.5 * a, 0.5 * math.sqrt(3.0) * a, 0.0],
        ],
        dtype=float,
    )
    basis_types = np.array([1, 2, 1, 2], dtype=int)

    coords: List[np.ndarray] = []
    types: List[int] = []
    for i in range(nx):
        for j in range(ny):
            offset = i * a1 + j * a2
            for basis_atom, atom_type in zip(basis, basis_types):
                coords.append(offset + basis_atom)
                types.append(int(atom_type))

    positions = np.asarray(coords, dtype=float)
    atom_types = np.asarray(types, dtype=int)
    positions[:, 0] -= positions[:, 0].min()
    positions[:, 1] -= positions[:, 1].min()
    trim_cutoff = 1.2 * float(a)
    positions, atom_types, trim_meta = _trim_dangling_edge_atoms(
        positions,
        atom_types,
        cutoff=trim_cutoff,
    )

    metadata = {
        "base_b_n_bond_length": float(a),
        "effective_b_n_bond_length": float(a),
        "scale_factor_to_graphene_extent": 1.0,
        "initial_atom_count": int(len(types)),
        "trimmed_atom_count": int(len(atom_types)),
        "trimmed_dangling_atoms": int(trim_meta["atoms_removed"]),
        "dangling_trim_rounds": int(trim_meta["trim_rounds"]),
        "raw_x_extent": float(positions[:, 0].max() - positions[:, 0].min()),
        "raw_y_extent": float(positions[:, 1].max() - positions[:, 1].min()),
    }

    if match_graphene_reference_extent:
        target_extent = _reference_graphene_extent(graphene_reference_data)
        if target_extent is not None:
            target_x, target_y = target_extent
            current_x = metadata["raw_x_extent"]
            current_y = metadata["raw_y_extent"]
            if current_x > 0.0 and current_y > 0.0:
                scale_x = target_x / current_x
                scale_y = target_y / current_y
                scale = 0.5 * (scale_x + scale_y)
                positions[:, :2] *= scale
                metadata["scale_factor_to_graphene_extent"] = float(scale)
                metadata["effective_b_n_bond_length"] = float(a * scale)
                metadata["raw_x_extent"] = float(positions[:, 0].max() - positions[:, 0].min())
                metadata["raw_y_extent"] = float(positions[:, 1].max() - positions[:, 1].min())

    return positions, atom_types, metadata


def _build_hbn_specimen(
    *,
    settings: HBNExTePBackendSettings,
    cell_numbers: tuple[int, int],
    project_root: Path,
) -> tuple[np.ndarray, np.ndarray, dict[str, float]]:
    geometry_builder = str(settings.geometry_builder).strip().lower()
    graphene_reference_data = project_root / settings.graphene_reference_data
    if geometry_builder == "graphene_reference_template":
        return _build_hbn_armchair_specimen_from_graphene_template(
            graphene_reference_data=graphene_reference_data,
            b_n_bond_length=settings.b_n_bond_length,
            match_graphene_reference_extent=settings.match_graphene_reference_extent,
        )
    if geometry_builder == "true_hbn_supercell_builder":
        return _build_true_hbn_supercell_builder(
            b_n_bond_length=settings.b_n_bond_length,
            cell_numbers=cell_numbers,
        )
    if geometry_builder == "legacy_rectangular_builder":
        return _build_hbn_rectangular_monolayer(
            b_n_bond_length=settings.b_n_bond_length,
            cell_numbers=cell_numbers,
            graphene_reference_data=graphene_reference_data,
            match_graphene_reference_extent=settings.match_graphene_reference_extent,
        )
    raise ValueError(f"Unsupported geometry_builder: {settings.geometry_builder}")


def _parse_final_minimize_energy_ev(log_file: Path) -> float:
    text = log_file.read_text(encoding="utf-8", errors="ignore")
    stats_match = re.search(
        r"Energy initial, next-to-last, final =\s*\n\s*([^\n]+)",
        text,
        flags=re.MULTILINE,
    )
    if stats_match:
        values = [float(part) for part in stats_match.group(1).split()[:3]]
        if values:
            return float(values[-1])

    data_lines: list[list[str]] = []
    capture = False
    for line in text.splitlines():
        if line.strip().startswith("Step") and "TotEng" in line:
            capture = True
            continue
        if not capture:
            continue
        parts = line.split()
        if len(parts) >= 5 and parts[0].isdigit():
            data_lines.append(parts)
        elif data_lines:
            break
    if data_lines:
        return float(data_lines[-1][4])

    raise ValueError(f"Failed to parse final minimized energy from {log_file}")


def _formation_reference_cache_key(
    *,
    settings: HBNExTePBackendSettings,
    cell_numbers: tuple[int, int],
) -> str:
    payload = {
        "geometry_builder": settings.geometry_builder,
        "b_n_bond_length": settings.b_n_bond_length,
        "cell_numbers": list(cell_numbers),
        "box_buffer_xy": settings.box_buffer_xy,
        "z_half_span": settings.z_half_span,
        "match_graphene_reference_extent": settings.match_graphene_reference_extent,
        "graphene_reference_data": settings.graphene_reference_data,
    }
    encoded = json.dumps(payload, sort_keys=True).encode("utf-8")
    return hashlib.sha1(encoded).hexdigest()[:16]


def _cache_pristine_reference(
    *,
    cache_key: str,
    summary: Dict[str, float | int | str | bool],
) -> Dict[str, float | int | str | bool]:
    _PRISTINE_REFERENCE_CACHE[cache_key] = summary
    return summary


def _get_or_create_pristine_reference(
    *,
    settings: HBNExTePBackendSettings,
    cell_numbers: tuple[int, int],
    lammps_executable: str,
    project_root: Path,
) -> Dict[str, float | int | str | bool]:
    cache_key = _formation_reference_cache_key(settings=settings, cell_numbers=cell_numbers)
    cached = _PRISTINE_REFERENCE_CACHE.get(cache_key)
    if cached is not None:
        return cached

    cache_dir = project_root / "tmp" / "hbn_pristine_reference_cache" / cache_key
    cache_dir.mkdir(parents=True, exist_ok=True)
    summary_file = cache_dir / "reference_summary.json"
    if summary_file.exists():
        loaded = json.loads(summary_file.read_text(encoding="utf-8"))
        return _cache_pristine_reference(cache_key=cache_key, summary=loaded)

    positions, atom_types, structure_meta = _build_hbn_specimen(
        settings=settings,
        cell_numbers=cell_numbers,
        project_root=project_root,
    )
    structure_file = cache_dir / "pristine_reference.data"
    _write_atomic_lammps_data(
        structure_file,
        positions,
        atom_types,
        box_buffer_xy=settings.box_buffer_xy,
        z_half_span=settings.z_half_span,
    )
    _write_sanitized_bn_extep(cache_dir, _canonical_bn_extep())
    minimize_input = _write_minimize_input(
        cache_dir,
        settings,
        structure_filename=structure_file.name,
    )
    minimize_proc, minimize_runtime = _run_lammps_with_fallback(
        minimize_input,
        lammps_executable=lammps_executable,
        mpi_ranks=settings.mpi_ranks,
        omp_threads=settings.omp_threads,
        use_omp_package=settings.use_omp_package,
        cwd=cache_dir,
    )
    minimized_energy_ev = _parse_final_minimize_energy_ev(cache_dir / "hbn_extep_minimize.log")
    minimized_atoms = int(len(atom_types))
    mu_b_ev = float(minimized_energy_ev / max(1, minimized_atoms))
    mu_n_ev = float(minimized_energy_ev / max(1, minimized_atoms))
    mu_bn_pair_ev = float(minimized_energy_ev / max(1, minimized_atoms // 2))
    summary = {
        "cache_key": cache_key,
        "reference_case_dir": str(cache_dir),
        "geometry_source": str(structure_meta.get("geometry_source", "")),
        "reference_energy_ev": float(minimized_energy_ev),
        "reference_atom_count": int(minimized_atoms),
        "reference_bn_pair_count": int(minimized_atoms // 2),
        "mu_b_ev": mu_b_ev,
        "mu_n_ev": mu_n_ev,
        "mu_bn_pair_ev": mu_bn_pair_ev,
        "minimize_returncode": int(minimize_proc.returncode),
        "runtime_info": minimize_runtime,
    }
    summary_file.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return _cache_pristine_reference(cache_key=cache_key, summary=summary)


def _build_neighbor_pairs(
    positions: np.ndarray,
    atom_types: np.ndarray,
    cutoff: float,
) -> List[tuple[int, int]]:
    pairs: List[tuple[int, int]] = []
    for i in range(len(positions)):
        for j in range(i + 1, len(positions)):
            if atom_types[i] == atom_types[j]:
                continue
            dist = float(np.linalg.norm(positions[i, :2] - positions[j, :2]))
            if dist <= cutoff:
                pairs.append((i, j))
    return pairs


def _build_hetero_neighbor_map(
    positions: np.ndarray,
    atom_types: np.ndarray,
    *,
    cutoff: float,
) -> dict[int, list[int]]:
    neighbor_map = {idx: [] for idx in range(len(positions))}
    for atom_a, atom_b in _build_neighbor_pairs(positions, atom_types, cutoff=cutoff):
        neighbor_map[atom_a].append(atom_b)
        neighbor_map[atom_b].append(atom_a)
    return neighbor_map


def _apply_sw_like_rotation_pairs(
    positions: np.ndarray,
    atom_types: np.ndarray,
    rotation_pairs: Sequence[tuple[int, int]],
    *,
    cutoff: float,
    bond_length: float,
) -> tuple[np.ndarray, list[tuple[int, int]]]:
    """
    Apply a minimal bond-rotation-like seed for h-BN SW-like defects.

    This is intentionally a proof-of-concept geometry operator rather than a
    validated h-BN defect model. The goal is to seed a local 5-7-7-5-like
    perturbation in which the rotated atoms are moved toward the opposite
    same-species neighborhoods, which favors emergence of N-N / B-B wrong-bond
    motifs after ExTeP relaxation.
    """
    mutated_positions = positions.copy()
    applied_pairs: list[tuple[int, int]] = []

    for atom_a, atom_b in rotation_pairs:
        if atom_a >= len(mutated_positions) or atom_b >= len(mutated_positions):
            continue
        if atom_types[atom_a] == atom_types[atom_b]:
            continue

        neighbor_map = _build_hetero_neighbor_map(
            mutated_positions,
            atom_types,
            cutoff=cutoff,
        )
        neighbors_a = [idx for idx in neighbor_map.get(atom_a, []) if idx != atom_b]
        neighbors_b = [idx for idx in neighbor_map.get(atom_b, []) if idx != atom_a]
        if len(neighbors_a) != 2 or len(neighbors_b) != 2:
            continue

        pos_a = mutated_positions[atom_a, :2].copy()
        pos_b = mutated_positions[atom_b, :2].copy()
        delta = pos_b - pos_a
        bond_norm = float(np.linalg.norm(delta))
        if bond_norm < 1e-8:
            continue

        midpoint = 0.5 * (pos_a + pos_b)
        perpendicular = np.asarray([-delta[1], delta[0]], dtype=float)
        perp_norm = float(np.linalg.norm(perpendicular))
        if perp_norm < 1e-8:
            continue
        perpendicular /= perp_norm

        candidate_1 = midpoint + 0.5 * float(bond_length) * perpendicular
        candidate_2 = midpoint - 0.5 * float(bond_length) * perpendicular

        # If atom_a is B, its target same-species neighborhood lives on the
        # far side of atom_b, and vice versa. Assign the two rotated positions
        # to minimize distance to those opposite same-species centroids.
        centroid_a_target = np.mean(mutated_positions[neighbors_b, :2], axis=0)
        centroid_b_target = np.mean(mutated_positions[neighbors_a, :2], axis=0)
        score_direct = float(
            np.linalg.norm(candidate_1 - centroid_a_target)
            + np.linalg.norm(candidate_2 - centroid_b_target)
        )
        score_swapped = float(
            np.linalg.norm(candidate_2 - centroid_a_target)
            + np.linalg.norm(candidate_1 - centroid_b_target)
        )

        if score_direct <= score_swapped:
            mutated_positions[atom_a, :2] = candidate_1
            mutated_positions[atom_b, :2] = candidate_2
        else:
            mutated_positions[atom_a, :2] = candidate_2
            mutated_positions[atom_b, :2] = candidate_1

        applied_pairs.append((atom_a, atom_b))

    return mutated_positions, applied_pairs


def _sample_disjoint_pairs(
    pairs: Sequence[tuple[int, int]],
    count: int,
    rng: np.random.Generator,
    forbidden_atoms: set[int],
) -> List[tuple[int, int]]:
    if count <= 0:
        return []
    shuffled = list(pairs)
    rng.shuffle(shuffled)
    chosen: List[tuple[int, int]] = []
    used = set(forbidden_atoms)
    for a, b in shuffled:
        if a in used or b in used:
            continue
        chosen.append((a, b))
        used.add(a)
        used.add(b)
        if len(chosen) == count:
            break
    return chosen


def _ordered_bn_pair(
    atom_a: int,
    atom_b: int,
    atom_types: np.ndarray,
) -> tuple[int, int]:
    if atom_types[atom_a] == 1 and atom_types[atom_b] == 2:
        return atom_a, atom_b
    if atom_types[atom_a] == 2 and atom_types[atom_b] == 1:
        return atom_b, atom_a
    raise ValueError(f"Expected unlike B/N pair, got atom types {atom_types[atom_a]} and {atom_types[atom_b]}")


def _rank_center_gauge_bn_pairs(
    positions: np.ndarray,
    atom_types: np.ndarray,
    bn_pairs: Sequence[tuple[int, int]],
    *,
    x_fraction_range: Sequence[float],
    y_fraction_range: Sequence[float],
    forbidden_atoms: set[int],
) -> List[tuple[int, int]]:
    if not bn_pairs:
        return []

    x_min = float(positions[:, 0].min())
    x_max = float(positions[:, 0].max())
    y_min = float(positions[:, 1].min())
    y_max = float(positions[:, 1].max())
    x_span = x_max - x_min
    y_span = y_max - y_min
    x_lo = x_min + float(x_fraction_range[0]) * x_span
    x_hi = x_min + float(x_fraction_range[1]) * x_span
    y_lo = y_min + float(y_fraction_range[0]) * y_span
    y_hi = y_min + float(y_fraction_range[1]) * y_span
    x_center = x_min + 0.5 * x_span
    y_center = y_min + 0.5 * y_span

    candidates: List[tuple[float, float, float, int, int]] = []
    fallback: List[tuple[float, float, float, int, int]] = []
    for atom_a, atom_b in bn_pairs:
        if atom_a in forbidden_atoms or atom_b in forbidden_atoms:
            continue
        b_idx, n_idx = _ordered_bn_pair(atom_a, atom_b, atom_types)
        midpoint = 0.5 * (positions[atom_a, :2] + positions[atom_b, :2])
        score = float((midpoint[0] - x_center) ** 2 + (midpoint[1] - y_center) ** 2)
        record = (score, float(midpoint[0]), float(midpoint[1]), b_idx, n_idx)
        fallback.append(record)
        if x_lo <= midpoint[0] <= x_hi and y_lo <= midpoint[1] <= y_hi:
            candidates.append(record)

    pool = candidates if candidates else fallback
    if not pool:
        return []

    pool.sort(key=lambda item: (item[0], item[1], item[2], item[3], item[4]))
    return [(b_idx, n_idx) for _, _, _, b_idx, n_idx in pool]


def _select_center_gauge_bn_pair(
    positions: np.ndarray,
    atom_types: np.ndarray,
    bn_pairs: Sequence[tuple[int, int]],
    *,
    x_fraction_range: Sequence[float],
    y_fraction_range: Sequence[float],
    forbidden_atoms: set[int],
) -> tuple[int, int] | None:
    ranked = _rank_center_gauge_bn_pairs(
        positions,
        atom_types,
        bn_pairs,
        x_fraction_range=x_fraction_range,
        y_fraction_range=y_fraction_range,
        forbidden_atoms=forbidden_atoms,
    )
    return ranked[0] if ranked else None


def _select_ranked_disjoint_bn_pairs(
    ranked_pairs: Sequence[tuple[int, int]],
    count: int,
    forbidden_atoms: set[int],
) -> List[tuple[int, int]]:
    if count <= 0:
        return []
    chosen: List[tuple[int, int]] = []
    used = set(forbidden_atoms)
    for pair in ranked_pairs:
        atom_a, atom_b = pair
        if atom_a in used or atom_b in used:
            continue
        chosen.append(pair)
        used.add(atom_a)
        used.add(atom_b)
        if len(chosen) == count:
            break
    return chosen


def _select_ranked_single_vacancies(
    ranked_pairs: Sequence[tuple[int, int]],
    *,
    count_b: int,
    count_n: int,
    forbidden_atoms: set[int],
) -> tuple[List[int], List[int], set[int], int, int]:
    """
    Select center-gauge single vacancies from ranked B-N pairs.

    We mark both atoms in the chosen local pair as used so the single-vacancy
    events remain spatially separated, which is especially important for the
    higher-density sensitivity sweeps.
    """
    removed_b: List[int] = []
    removed_n: List[int] = []
    used = set(forbidden_atoms)
    remaining_b = int(count_b)
    remaining_n = int(count_n)

    for b_idx, n_idx in ranked_pairs:
        if b_idx in used or n_idx in used:
            continue
        if remaining_b <= 0 and remaining_n <= 0:
            break

        # Prefer whichever species still has more events left to place.
        choose_b = remaining_b > 0 and (remaining_b >= remaining_n or remaining_n <= 0)
        if choose_b:
            removed_b.append(b_idx)
            remaining_b -= 1
        elif remaining_n > 0:
            removed_n.append(n_idx)
            remaining_n -= 1
        else:
            continue

        used.add(b_idx)
        used.add(n_idx)

    return removed_b, removed_n, used, remaining_b, remaining_n


def _apply_hbn_defects(
    positions: np.ndarray,
    atom_types: np.ndarray,
    config: Mapping[str, object],
    *,
    rng: np.random.Generator,
    bond_length: float,
) -> tuple[np.ndarray, np.ndarray, Dict[str, int], np.ndarray]:
    derived_fractions = dict(config.get("derived_defect_fractions", {}))  # type: ignore[arg-type]
    derived_metrics = dict(config.get("derived_defect_metrics", {}))  # type: ignore[arg-type]
    defect_site_policy = dict(config.get("defect_site_policy", {}))  # type: ignore[arg-type]
    rho_evt = float(derived_metrics.get("rho_evt", config["defect_event_density_range"][0]))  # type: ignore[index]

    n_bn_pairs = len(atom_types) // 2
    n_events = int(round(rho_evt * n_bn_pairs))
    if rho_evt > 0.0 and n_events == 0:
        n_events = 1

    fractions = {
        "V_B": float(derived_fractions.get("b_vacancy_fraction", 0.0)),
        "V_N": float(derived_fractions.get("n_vacancy_fraction", 0.0)),
        "V_BN": float(derived_fractions.get("bn_divacancy_fraction", 0.0)),
        "AS_pair": float(derived_fractions.get("antisite_pair_fraction", 0.0)),
        "SW_BN_like": float(derived_fractions.get("sw_like_fraction", 0.0)),
    }

    counts = _largest_remainder_counts(n_events, fractions)
    cutoff = 1.2 * bond_length
    bn_pairs = _build_neighbor_pairs(positions, atom_types, cutoff=cutoff)
    x_fraction_range = defect_site_policy.get("x_fraction_range", (0.35, 0.65))  # type: ignore[assignment]
    y_fraction_range = defect_site_policy.get("y_fraction_range", (0.25, 0.75))  # type: ignore[assignment]
    single_vacancy_mode = str(defect_site_policy.get("single_vacancy_mode", "")).strip().lower()
    pair_event_mode = str(defect_site_policy.get("pair_event_mode", "")).strip().lower()
    ranked_center_pairs = (
        _rank_center_gauge_bn_pairs(
            positions,
            atom_types,
            bn_pairs,
            x_fraction_range=x_fraction_range,  # type: ignore[arg-type]
            y_fraction_range=y_fraction_range,  # type: ignore[arg-type]
            forbidden_atoms=set(),
        )
        if single_vacancy_mode == "paired_center_gauge" or pair_event_mode == "paired_center_gauge"
        else []
    )

    used_atoms: set[int] = set()
    if pair_event_mode == "paired_center_gauge":
        divacancy_pairs = _select_ranked_disjoint_bn_pairs(ranked_center_pairs, counts["V_BN"], used_atoms)
    else:
        divacancy_pairs = _sample_disjoint_pairs(bn_pairs, counts["V_BN"], rng, used_atoms)
    used_atoms.update(atom for pair in divacancy_pairs for atom in pair)

    if pair_event_mode == "paired_center_gauge":
        antisite_pairs = _select_ranked_disjoint_bn_pairs(ranked_center_pairs, counts["AS_pair"], used_atoms)
    else:
        antisite_pairs = _sample_disjoint_pairs(bn_pairs, counts["AS_pair"], rng, used_atoms)
    used_atoms.update(atom for pair in antisite_pairs for atom in pair)

    removed_b: List[int] = []
    removed_n: List[int] = []
    remaining_v_b = counts["V_B"]
    remaining_v_n = counts["V_N"]
    if single_vacancy_mode == "paired_center_gauge" and ranked_center_pairs:
        (
            removed_b,
            removed_n,
            used_atoms_after_singles,
            remaining_v_b,
            remaining_v_n,
        ) = _select_ranked_single_vacancies(
            ranked_center_pairs,
            count_b=remaining_v_b,
            count_n=remaining_v_n,
            forbidden_atoms=used_atoms,
        )
        used_atoms = used_atoms_after_singles

    if pair_event_mode == "paired_center_gauge":
        sw_like_pairs = _select_ranked_disjoint_bn_pairs(ranked_center_pairs, counts["SW_BN_like"], used_atoms)
    else:
        sw_like_pairs = _sample_disjoint_pairs(bn_pairs, counts["SW_BN_like"], rng, used_atoms)
    used_atoms.update(atom for pair in sw_like_pairs for atom in pair)

    available_b = [idx for idx, atom_type in enumerate(atom_types) if atom_type == 1 and idx not in used_atoms]
    available_n = [idx for idx, atom_type in enumerate(atom_types) if atom_type == 2 and idx not in used_atoms]
    rng.shuffle(available_b)
    rng.shuffle(available_n)
    removed_b.extend(available_b[:remaining_v_b])
    removed_n.extend(available_n[:remaining_v_n])

    mutated_types = atom_types.copy()
    for a, b in antisite_pairs:
        mutated_types[a], mutated_types[b] = mutated_types[b], mutated_types[a]

    mutated_positions, applied_sw_like_pairs = _apply_sw_like_rotation_pairs(
        positions,
        mutated_types,
        sw_like_pairs,
        cutoff=cutoff,
        bond_length=bond_length,
    )

    atoms_to_remove = set(removed_b) | set(removed_n)
    atoms_to_remove.update(atom for pair in divacancy_pairs for atom in pair)

    keep_mask = np.array([idx not in atoms_to_remove for idx in range(len(atom_types))], dtype=bool)
    final_positions = mutated_positions[keep_mask].copy()
    final_types = mutated_types[keep_mask].copy()

    defect_centers: List[np.ndarray] = []
    for atom_idx in removed_b:
        defect_centers.append(positions[atom_idx, :3].copy())
    for atom_idx in removed_n:
        defect_centers.append(positions[atom_idx, :3].copy())
    for a, b in divacancy_pairs:
        defect_centers.append(((positions[a, :3] + positions[b, :3]) / 2.0).copy())
    for a, b in antisite_pairs:
        defect_centers.append(((positions[a, :3] + positions[b, :3]) / 2.0).copy())
    for a, b in applied_sw_like_pairs:
        defect_centers.append(((mutated_positions[a, :3] + mutated_positions[b, :3]) / 2.0).copy())

    actual_counts = {
        "event_target_total": int(n_events),
        "event_actual_total": int(len(removed_b) + len(removed_n) + len(divacancy_pairs) + len(antisite_pairs) + len(applied_sw_like_pairs)),
        "V_B": int(len(removed_b)),
        "V_N": int(len(removed_n)),
        "V_BN": int(len(divacancy_pairs)),
        "AS_pair": int(len(antisite_pairs)),
        "SW_BN_like": int(len(applied_sw_like_pairs)),
        "atoms_removed": int(len(atoms_to_remove)),
    }
    defect_centers_array = (
        np.asarray(defect_centers, dtype=float)
        if defect_centers
        else np.zeros((0, 3), dtype=float)
    )
    return final_positions, final_types, actual_counts, defect_centers_array


def _write_atomic_lammps_data(
    output_file: Path,
    positions: np.ndarray,
    atom_types: np.ndarray,
    *,
    box_buffer_xy: float,
    z_half_span: float,
) -> dict[str, float]:
    positions = positions.copy()
    positions[:, 0] -= positions[:, 0].min()
    positions[:, 1] -= positions[:, 1].min()

    x_max = float(positions[:, 0].max())
    y_max = float(positions[:, 1].max())
    sim_box = SimBox(
        (-box_buffer_xy, x_max + box_buffer_xy),
        (-box_buffer_xy, y_max + box_buffer_xy),
        (-z_half_span, z_half_span),
    )
    atom_type_defs = {
        1: AtomType(1, 10.81),
        2: AtomType(2, 14.007),
    }
    atoms = {
        idx + 1: Atom(
            idx + 1,
            int(atom_types[idx]),
            (
                float(positions[idx, 0]),
                float(positions[idx, 1]),
                float(positions[idx, 2]),
            ),
        )
        for idx in range(len(positions))
    }
    data = LammpsData(sim_box, atom_type_defs, atoms)
    data.write(output_file)
    return {
        "xlo": float(sim_box.x[0]),
        "xhi": float(sim_box.x[1]),
        "ylo": float(sim_box.y[0]),
        "yhi": float(sim_box.y[1]),
        "zlo": float(sim_box.z[0]),
        "zhi": float(sim_box.z[1]),
        "atom_count": float(len(atoms)),
    }


def _write_minimize_input(
    case_dir: Path,
    settings: HBNExTePBackendSettings,
    structure_filename: str,
) -> Path:
    script = f"""# h-BN ExTeP minimization
log             hbn_extep_minimize.log
units           metal
dimension       3
boundary        p p p
atom_style      atomic

read_data       {structure_filename}

pair_style      extep
pair_coeff      * * BN.extep B N

neighbor        2.0 bin
neigh_modify    every 1 delay 0 check yes

min_style       cg
minimize        1e-10 1e-10 10000 100000

write_data      hbn_monolayer_minimized.data
"""
    path = case_dir / "hbn_extep_minimize.in"
    path.write_text(script, encoding="utf-8")
    return path


def _write_tensile_input_box_deform(
    case_dir: Path,
    settings: HBNExTePBackendSettings,
) -> Path:
    edge_width = settings.edge_width
    script = f"""# h-BN ExTeP tensile
log             hbn_extep_tensile_main.log
units           metal
dimension       3
boundary        p p p
atom_style      atomic
neighbor        0.3 bin
neigh_modify    delay 0
timestep        {settings.tensile_timestep_ps:.6f}

read_data       hbn_monolayer_minimized.data

pair_style      extep
pair_coeff      * * BN.extep B N

variable        edge_width equal {edge_width:.6f}
variable        left_end equal bound(all,xmin)+v_edge_width
variable        right_start equal bound(all,xmax)-v_edge_width

region          left block INF ${{left_end}} INF INF INF INF units box
region          right block ${{right_start}} INF INF INF INF INF units box
group           left region left
group           right region right
group           boundary union left right
group           mobile subtract all boundary

min_style       cg
minimize        1e-10 1e-10 5000 5000

velocity        mobile create {settings.tensile_temperature_k:.2f} 4928459 dist gaussian units box
velocity        left set 0.0 0.0 0.0 units box
velocity        right set 0.0 0.0 0.0 units box

compute         stress_atoms mobile stress/atom NULL
compute         stress_sum mobile reduce sum c_stress_atoms[1] c_stress_atoms[2]

variable        l_x equal lx
variable        lx0 equal ${{l_x}}
variable        effective_lx equal lx-2.0*v_edge_width
variable        thickness equal {settings.thickness_angstrom:.6f}
variable        CorVol equal ly*v_effective_lx*v_thickness
variable        stress_xx equal c_stress_sum[1]/(v_CorVol*10000)
variable        strain equal (lx-v_lx0)/v_lx0

fix             freeze boundary setforce 0 0 0
fix             eq all nvt temp {settings.tensile_temperature_k:.2f} {settings.tensile_temperature_k:.2f} 0.01
thermo          1000
thermo_modify   lost ignore
run             {settings.tensile_pre_relax_steps}
unfix           eq
reset_timestep  0

thermo_style    custom step press v_strain v_stress_xx temp lx ly lz vol
thermo          500
thermo_modify   flush yes
log             hbn_extep_tensile_stress_strain.log
fix             load_thermo all nvt temp {settings.tensile_temperature_k:.2f} {settings.tensile_temperature_k:.2f} 0.01
fix             deform_x all deform 500 x erate {settings.tensile_erate:.6f} remap x
dump            trajectory all custom 500 hbn_extep_tensile.lammpstrj id type x y z
dump_modify     trajectory sort id
run             {settings.tensile_steps}

write_data      hbn_extep_stretched.data
"""
    path = case_dir / "hbn_extep_tensile.in"
    path.write_text(script, encoding="utf-8")
    return path


def _write_tensile_input_quasistatic(
    case_dir: Path,
    settings: HBNExTePBackendSettings,
) -> Path:
    edge_width = settings.edge_width
    n_increments = int(settings.tensile_quasistatic_increments)
    total_strain = float(settings.tensile_total_strain)
    script = f"""# h-BN ExTeP tensile (quasi-static boundary protocol)
log             hbn_extep_tensile_main.log
units           metal
dimension       3
boundary        p p p
atom_style      atomic
neighbor        0.3 bin
neigh_modify    every 1 delay 0 check yes

read_data       hbn_monolayer_minimized.data

pair_style      extep
pair_coeff      * * BN.extep B N

variable        edge_width equal {edge_width:.6f}
variable        left_end equal bound(all,xmin)+v_edge_width
variable        right_start equal bound(all,xmax)-v_edge_width

region          left block INF ${{left_end}} INF INF INF INF units box
region          right block ${{right_start}} INF INF INF INF INF units box
group           left region left
group           right region right
group           grips union left right
group           mobile subtract all grips

min_style       cg
minimize        1e-10 1e-10 10000 100000

run             0
variable        gauge_length equal bound(all,xmax)-bound(all,xmin)
variable        gauge_width equal bound(all,ymax)-bound(all,ymin)
variable        gauge_length0 equal ${{gauge_length}}
variable        delta_per_step equal v_gauge_length0*{total_strain:.8f}/{n_increments}
variable        thickness equal {settings.thickness_angstrom:.6f}

compute         stress_atoms all stress/atom NULL
compute         stress_sum all reduce sum c_stress_atoms[1]
variable        cur_lx equal bound(all,xmax)-bound(all,xmin)
variable        cur_ly equal bound(all,ymax)-bound(all,ymin)
variable        CorVol equal v_cur_lx*v_cur_ly*v_thickness
variable        stress_xx equal c_stress_sum/(v_CorVol*10000)
variable        strain equal (v_cur_lx-v_gauge_length0)/v_gauge_length0

fix             hold_left left setforce 0 0 0
fix             hold_right right setforce 0 0 0

thermo_style    custom step v_strain v_stress_xx pe lx ly lz vol
thermo          1
thermo_modify   flush yes
log             hbn_extep_tensile_stress_strain.log

label           tensile_loop
variable        i loop {n_increments}

displace_atoms  right move ${{delta_per_step}} 0.0 0.0 units box
min_style       cg
minimize        1e-10 1e-10 2000 20000

next            i
jump            SELF tensile_loop

write_data      hbn_extep_stretched.data
"""
    path = case_dir / "hbn_extep_tensile.in"
    path.write_text(script, encoding="utf-8")
    return path


def _write_tensile_input_dynamic_grip_pull(
    case_dir: Path,
    settings: HBNExTePBackendSettings,
) -> Path:
    edge_width = settings.edge_width
    timestep = settings.tensile_timestep_ps
    total_steps = int(settings.tensile_steps)
    total_strain = float(settings.tensile_total_strain)
    langevin_seed = int(settings.random_seed) + 17029
    script = f"""# h-BN ExTeP tensile (dynamic grip-pull protocol)
log             hbn_extep_tensile_main.log
units           metal
dimension       3
boundary        f f f
atom_style      atomic
neighbor        0.3 bin
neigh_modify    every 1 delay 0 check yes
timestep        {timestep:.6f}

read_data       hbn_monolayer_minimized.data

pair_style      extep
pair_coeff      * * BN.extep B N

run             0
variable        xlo0 equal xlo
variable        xhi0 equal xhi
variable        ylo0 equal ylo
variable        yhi0 equal yhi
variable        lx0 equal bound(all,xmax)-bound(all,xmin)
variable        ly0 equal bound(all,ymax)-bound(all,ymin)
variable        pull_margin equal v_lx0*{total_strain:.8f}+20.0
variable        xhi1 equal v_xhi0+v_pull_margin
change_box      all x final ${{xlo0}} ${{xhi1}} boundary f f f

variable        edge_width equal {edge_width:.6f}
variable        left_end equal bound(all,xmin)+v_edge_width
variable        right_start equal bound(all,xmax)-v_edge_width

region          left block INF ${{left_end}} INF INF INF INF units box
region          right block ${{right_start}} INF INF INF INF INF units box
group           left region left
group           right region right
group           grips union left right
group           mobile subtract all grips

min_style       cg
minimize        1e-10 1e-10 10000 100000

velocity        mobile create {settings.tensile_temperature_k:.2f} {langevin_seed} dist gaussian units box
velocity        left set 0.0 0.0 0.0 units box
velocity        right set 0.0 0.0 0.0 units box

fix             hold_left left move linear 0.0 0.0 0.0 units box
fix             hold_right right move linear 0.0 0.0 0.0 units box
fix             integrate mobile nve
fix             thermostat mobile langevin {settings.tensile_temperature_k:.2f} {settings.tensile_temperature_k:.2f} 0.1 {langevin_seed} zero yes

thermo_style    custom step temp pe press
thermo          1000
thermo_modify   flush yes lost warn
run             {settings.tensile_pre_pull_equil_steps}

unfix           hold_right
run             0
reset_timestep  0
variable        left_inner0 equal bound(left,xmax)
variable        right_inner0 equal bound(right,xmin)
variable        gauge_length0 equal v_right_inner0-v_left_inner0
variable        gauge_width0 equal bound(all,ymax)-bound(all,ymin)
variable        thickness equal {settings.thickness_angstrom:.6f}
variable        pull_velocity equal (v_gauge_length0*{total_strain:.8f})/({total_steps}*{timestep:.6f})
fix             pull_right right move linear ${{pull_velocity}} 0.0 0.0 units box

compute         force_left left reduce sum fx
compute         force_right right reduce sum fx
variable        cur_ly equal bound(all,ymax)-bound(all,ymin)
variable        reaction_force_x equal 0.5*(abs(c_force_left)+abs(c_force_right))
variable        stress2d_x equal v_reaction_force_x/v_gauge_width0
variable        stress_xx equal (v_stress2d_x/v_thickness)*160.21766208
variable        strain equal (step*dt*v_pull_velocity)/v_gauge_length0

thermo_style    custom step temp v_strain v_stress_xx v_stress2d_x c_force_left c_force_right lx ly pe
thermo          500
thermo_modify   flush yes lost warn
log             hbn_extep_tensile_stress_strain.log
dump            trajectory all custom 1000 hbn_extep_tensile.lammpstrj id type x y z
dump_modify     trajectory sort id

run             {total_steps}

write_data      hbn_extep_stretched.data
"""
    path = case_dir / "hbn_extep_tensile.in"
    path.write_text(script, encoding="utf-8")
    return path


def _write_tensile_input_dynamic_symmetric_grip_pull(
    case_dir: Path,
    settings: HBNExTePBackendSettings,
) -> Path:
    edge_width = settings.edge_width
    timestep = settings.tensile_timestep_ps
    total_steps = int(settings.tensile_steps)
    total_strain = float(settings.tensile_total_strain)
    langevin_seed = int(settings.random_seed) + 17029
    script = f"""# h-BN ExTeP tensile (dynamic symmetric grip-pull protocol)
log             hbn_extep_tensile_main.log
units           metal
dimension       3
boundary        f f f
atom_style      atomic
neighbor        0.3 bin
neigh_modify    every 1 delay 0 check yes
timestep        {timestep:.6f}

read_data       hbn_monolayer_minimized.data

pair_style      extep
pair_coeff      * * BN.extep B N

run             0
variable        xlo0 equal xlo
variable        xhi0 equal xhi
variable        lx0 equal bound(all,xmax)-bound(all,xmin)
variable        pull_margin equal v_lx0*{total_strain:.8f}+20.0
variable        xlo1 equal v_xlo0-0.5*v_pull_margin
variable        xhi1 equal v_xhi0+0.5*v_pull_margin
change_box      all x final ${{xlo1}} ${{xhi1}} boundary f f f

variable        edge_width equal {edge_width:.6f}
variable        left_end equal bound(all,xmin)+v_edge_width
variable        right_start equal bound(all,xmax)-v_edge_width

region          left block INF ${{left_end}} INF INF INF INF units box
region          right block ${{right_start}} INF INF INF INF INF units box
group           left region left
group           right region right
group           grips union left right
group           mobile subtract all grips

min_style       cg
minimize        1e-10 1e-10 10000 100000

velocity        mobile create {settings.tensile_temperature_k:.2f} {langevin_seed} dist gaussian units box
velocity        left set 0.0 0.0 0.0 units box
velocity        right set 0.0 0.0 0.0 units box

fix             hold_left left move linear 0.0 0.0 0.0 units box
fix             hold_right right move linear 0.0 0.0 0.0 units box
fix             integrate mobile nve
fix             thermostat mobile langevin {settings.tensile_temperature_k:.2f} {settings.tensile_temperature_k:.2f} 0.1 {langevin_seed} zero yes

thermo_style    custom step temp pe press
thermo          1000
thermo_modify   flush yes lost warn
run             {settings.tensile_pre_pull_equil_steps}

unfix           hold_left
unfix           hold_right
run             0
reset_timestep  0
variable        left_inner0 equal bound(left,xmax)
variable        right_inner0 equal bound(right,xmin)
variable        gauge_length0 equal v_right_inner0-v_left_inner0
variable        gauge_width0 equal bound(all,ymax)-bound(all,ymin)
variable        thickness equal {settings.thickness_angstrom:.6f}
variable        pull_velocity_side equal (v_gauge_length0*{total_strain:.8f})/(2*{total_steps}*{timestep:.6f})
fix             pull_left left move linear -${{pull_velocity_side}} 0.0 0.0 units box
fix             pull_right right move linear ${{pull_velocity_side}} 0.0 0.0 units box

compute         force_left left reduce sum fx
compute         force_right right reduce sum fx
variable        reaction_force_x equal 0.5*(abs(c_force_left)+abs(c_force_right))
variable        stress2d_x equal v_reaction_force_x/v_gauge_width0
variable        stress_xx equal (v_stress2d_x/v_thickness)*160.21766208
variable        strain equal (2*step*dt*v_pull_velocity_side)/v_gauge_length0

thermo_style    custom step temp v_strain v_stress_xx v_stress2d_x c_force_left c_force_right lx ly pe
thermo          500
thermo_modify   flush yes lost warn
log             hbn_extep_tensile_stress_strain.log
dump            trajectory all custom 1000 hbn_extep_tensile.lammpstrj id type x y z
dump_modify     trajectory sort id

run             {total_steps}

write_data      hbn_extep_stretched.data
"""
    path = case_dir / "hbn_extep_tensile.in"
    path.write_text(script, encoding="utf-8")
    return path


def _run_lammps_input(
    input_file: Path,
    *,
    lammps_executable: str,
    mpi_ranks: int,
    omp_threads: int,
    use_omp_package: bool,
    cwd: Path,
) -> subprocess.CompletedProcess[str]:
    executable_name = Path(lammps_executable).name
    omp_args: list[str] = []
    if use_omp_package and omp_threads > 1:
        omp_args = ["-pk", "omp", str(omp_threads), "-sf", "omp"]
    if mpi_ranks > 1 and executable_name in {"lmp_mpi", "lmp_openmpi"}:
        command = ["mpirun", "-np", str(mpi_ranks), lammps_executable, *omp_args, "-in", input_file.name]
    else:
        command = [lammps_executable, *omp_args, "-in", input_file.name]
    return subprocess.run(
        command,
        cwd=cwd,
        capture_output=True,
        text=True,
        check=True,
        env={**os.environ, "OMP_NUM_THREADS": str(max(1, int(omp_threads)))},
    )


def _run_lammps_with_fallback(
    input_file: Path,
    *,
    lammps_executable: str,
    mpi_ranks: int,
    omp_threads: int,
    use_omp_package: bool,
    cwd: Path,
) -> tuple[subprocess.CompletedProcess[str], dict]:
    runtime_info = {
        "requested_lammps_executable": lammps_executable,
        "requested_mpi_ranks": mpi_ranks,
        "fallback_used": False,
        "actual_lammps_executable": lammps_executable,
        "actual_mpi_ranks": mpi_ranks,
    }
    try:
        result = _run_lammps_input(
            input_file,
            lammps_executable=lammps_executable,
            mpi_ranks=mpi_ranks,
            omp_threads=omp_threads,
            use_omp_package=use_omp_package,
            cwd=cwd,
        )
        return result, runtime_info
    except subprocess.CalledProcessError as exc:
        executable_name = Path(lammps_executable).name
        mpi_failed = (
            mpi_ranks > 1
            and executable_name in {"lmp_mpi", "lmp_openmpi"}
            and (
                "No sockets were able to be opened" in (exc.stderr or "")
                or "No network interfaces were found" in (exc.stderr or "")
                or "bind() failed" in (exc.stderr or "")
            )
        )
        if not mpi_failed:
            raise

        serial_executable = shutil.which("lmp_serial")
        if not serial_executable:
            raise

        runtime_info["fallback_used"] = True
        runtime_info["actual_lammps_executable"] = serial_executable
        runtime_info["actual_mpi_ranks"] = 1
        runtime_info["fallback_reason"] = "mpirun socket/network unavailable in current environment"
        runtime_info["original_stderr"] = exc.stderr or ""

        result = _run_lammps_input(
            input_file,
            lammps_executable=serial_executable,
            mpi_ranks=1,
            omp_threads=1,
            use_omp_package=False,
            cwd=cwd,
        )
        return result, runtime_info


def _write_defect_centers_file(defect_centers: np.ndarray, output_file: Path) -> Path:
    if defect_centers.size == 0:
        output_file.write_text("", encoding="utf-8")
    else:
        np.savetxt(output_file, defect_centers[:, :2], fmt="%.8f")
    return output_file


def _run_optional_hbn_xpfc_poc(
    *,
    structure_file: Path,
    defect_centers_file: Path,
    case_dir: Path,
    settings: HBNExTePBackendSettings,
) -> tuple[Path, dict]:
    from multiscale_modules.workflow.HBNSimulation import HBNSimulation

    xpfc_output_dir = case_dir / settings.xpfc_output_subdir
    overrides = settings.xpfc_simulation_overrides or {}
    simulation = HBNSimulation(
        str(structure_file),
        str(defect_centers_file),
        output_dir=str(xpfc_output_dir),
        simulation_overrides=overrides,
    )
    if not simulation.run():
        raise RuntimeError("HBNSimulation POC run failed")

    reconstructed = xpfc_output_dir / "reconstructed_from_hbn_xpfc.data"
    if not reconstructed.exists():
        raise FileNotFoundError(f"HBNSimulation did not produce {reconstructed}")

    target_file = case_dir / settings.xpfc_structure_filename
    shutil.copy2(reconstructed, target_file)

    metadata = {
        "xpfc_output_dir": str(xpfc_output_dir),
        "xpfc_reconstructed_source": str(reconstructed),
        "xpfc_structure_filename": str(target_file.name),
        "xpfc_simulation_overrides": overrides,
    }
    return target_file, metadata


def make_hbn_extep_backend_callback(
    settings: HBNExTePBackendSettings | None = None,
) -> callable:
    active_settings = settings or HBNExTePBackendSettings()

    def backend_callback(config: Dict[str, object], output_dir: str) -> Dict[str, float]:
        project_root = _project_root()
        case_dir = Path(output_dir).resolve()
        case_dir.mkdir(parents=True, exist_ok=True)
        bn_extep = _canonical_bn_extep()
        if active_settings.require_bn_extep and not bn_extep.exists():
            raise FileNotFoundError(f"BN.extep not found at {bn_extep}")

        cell_numbers = tuple(int(v) for v in config.get("cell_numbers", active_settings.cell_numbers))  # type: ignore[arg-type]
        positions, atom_types, structure_meta = _build_hbn_specimen(
            settings=active_settings,
            cell_numbers=cell_numbers,
            project_root=project_root,
        )

        rng = np.random.default_rng(active_settings.random_seed)
        final_positions, final_types, defect_counts, defect_centers = _apply_hbn_defects(
            positions,
            atom_types,
            config,
            rng=rng,
            bond_length=structure_meta["effective_b_n_bond_length"],
        )

        structure_file = case_dir / "hbn_with_defects_and_edges.data"
        box_meta = _write_atomic_lammps_data(
            structure_file,
            final_positions,
            final_types,
            box_buffer_xy=active_settings.box_buffer_xy,
            z_half_span=active_settings.z_half_span,
        )

        defect_centers_file = _write_defect_centers_file(
            defect_centers,
            case_dir / "hbn_defect_centers.txt",
        )

        xpfc_metadata = {
            "xpfc_enabled": bool(active_settings.use_xpfc_poc),
            "structure_used_for_lammps": structure_file.name,
        }
        structure_for_lammps = structure_file
        if active_settings.use_xpfc_poc:
            structure_for_lammps, xpfc_run_metadata = _run_optional_hbn_xpfc_poc(
                structure_file=structure_file,
                defect_centers_file=defect_centers_file,
                case_dir=case_dir,
                settings=active_settings,
            )
            xpfc_metadata.update(xpfc_run_metadata)
            xpfc_metadata["structure_used_for_lammps"] = structure_for_lammps.name

        _write_sanitized_bn_extep(case_dir, bn_extep)
        minimize_input = _write_minimize_input(
            case_dir,
            active_settings,
            structure_filename=structure_for_lammps.name,
        )
        if active_settings.tensile_protocol == "box_deform":
            tensile_input = _write_tensile_input_box_deform(case_dir, active_settings)
        elif active_settings.tensile_protocol == "quasistatic_boundary":
            tensile_input = _write_tensile_input_quasistatic(case_dir, active_settings)
        elif active_settings.tensile_protocol == "dynamic_grip_pull":
            tensile_input = _write_tensile_input_dynamic_grip_pull(case_dir, active_settings)
        elif active_settings.tensile_protocol == "dynamic_symmetric_grip_pull":
            tensile_input = _write_tensile_input_dynamic_symmetric_grip_pull(case_dir, active_settings)
        else:
            raise ValueError(
                f"Unsupported tensile_protocol: {active_settings.tensile_protocol}"
            )

        lammps_executable = _find_lammps_executable(active_settings.lammps_executable)
        minimize_proc, minimize_runtime = _run_lammps_with_fallback(
            minimize_input,
            lammps_executable=lammps_executable,
            mpi_ranks=active_settings.mpi_ranks,
            omp_threads=active_settings.omp_threads,
            use_omp_package=active_settings.use_omp_package,
            cwd=case_dir,
        )
        minimized_energy_ev = _parse_final_minimize_energy_ev(case_dir / "hbn_extep_minimize.log")
        tensile_proc, tensile_runtime = _run_lammps_with_fallback(
            tensile_input,
            lammps_executable=lammps_executable,
            mpi_ranks=active_settings.mpi_ranks,
            omp_threads=active_settings.omp_threads,
            use_omp_package=active_settings.use_omp_package,
            cwd=case_dir,
        )

        tensile_log = case_dir / "hbn_extep_tensile_stress_strain.log"
        analyzer = TensileAnalyzer(str(case_dir))
        df = analyzer.extract_lammps_data(str(tensile_log))
        youngs_modulus, fracture_strength, toughness = analyzer.calculate_mechanical_properties(df)
        youngs_modulus = float(max(0.0, youngs_modulus))
        fracture_strength = float(max(0.0, fracture_strength))
        toughness = float(max(0.0, toughness))

        cache_key = _formation_reference_cache_key(
            settings=active_settings,
            cell_numbers=cell_numbers,
        )
        removed_b = int(defect_counts["V_B"]) + int(defect_counts["V_BN"])
        removed_n = int(defect_counts["V_N"]) + int(defect_counts["V_BN"])
        if int(defect_counts["event_actual_total"]) == 0:
            pristine_reference = _cache_pristine_reference(
                cache_key=cache_key,
                summary={
                    "cache_key": cache_key,
                    "reference_case_dir": str(case_dir),
                    "geometry_source": str(structure_meta.get("geometry_source", "")),
                    "reference_energy_ev": float(minimized_energy_ev),
                    "reference_atom_count": int(box_meta["atom_count"]),
                    "reference_bn_pair_count": int(int(box_meta["atom_count"]) // 2),
                    "mu_b_ev": float(minimized_energy_ev / max(1, int(box_meta["atom_count"]))),
                    "mu_n_ev": float(minimized_energy_ev / max(1, int(box_meta["atom_count"]))),
                    "mu_bn_pair_ev": float(minimized_energy_ev / max(1, int(box_meta["atom_count"]) // 2)),
                    "minimize_returncode": int(minimize_proc.returncode),
                    "runtime_info": minimize_runtime,
                    "reference_source": "current_case",
                },
            )
            formation_energy_proxy_ev = 0.0
        else:
            pristine_reference = _get_or_create_pristine_reference(
                settings=active_settings,
                cell_numbers=cell_numbers,
                lammps_executable=lammps_executable,
                project_root=project_root,
            )
            formation_energy_proxy_ev = float(
                minimized_energy_ev
                - float(pristine_reference["reference_energy_ev"])
                + removed_b * float(pristine_reference["mu_b_ev"])
                + removed_n * float(pristine_reference["mu_n_ev"])
            )
        formation_energy_per_event_ev = float(
            formation_energy_proxy_ev / max(1, int(defect_counts["event_actual_total"]))
        )

        backend_summary = {
            "settings": asdict(active_settings),
            "structure_meta": structure_meta,
            "box_meta": box_meta,
            "defect_counts": defect_counts,
            "minimized_total_energy_ev": float(minimized_energy_ev),
            "formation_energy": {
                "method": "symmetric_pristine_reservoir_proxy",
                "cache_key": cache_key,
                "reference_energy_ev": float(pristine_reference["reference_energy_ev"]),
                "reference_atom_count": int(pristine_reference["reference_atom_count"]),
                "reference_bn_pair_count": int(pristine_reference["reference_bn_pair_count"]),
                "mu_b_ev": float(pristine_reference["mu_b_ev"]),
                "mu_n_ev": float(pristine_reference["mu_n_ev"]),
                "mu_bn_pair_ev": float(pristine_reference["mu_bn_pair_ev"]),
                "removed_b_atoms": int(removed_b),
                "removed_n_atoms": int(removed_n),
                "formation_energy_proxy_ev": float(formation_energy_proxy_ev),
                "formation_energy_per_event_ev": float(formation_energy_per_event_ev),
                "reference_case_dir": str(pristine_reference["reference_case_dir"]),
            },
            "defect_centers_file": str(defect_centers_file),
            "xpfc": xpfc_metadata,
            "lammps_executable": lammps_executable,
            "minimize_runtime": minimize_runtime,
            "tensile_runtime": tensile_runtime,
            "minimize_returncode": minimize_proc.returncode,
            "tensile_returncode": tensile_proc.returncode,
            "objectives": {
                "youngs_modulus": float(youngs_modulus),
                "bending_rigidity": 0.0,
                "toughness": float(toughness),
                "fracture_strength": float(fracture_strength),
            },
            "notes": [
                "bending_rigidity is currently a placeholder value 0.0 in the ExTeP backend",
                "geometry is now built from the selected h-BN specimen builder instead of inheriting graphene template geometry unless explicitly requested",
                "if xpfc_enabled is true, ExTeP minimize/tensile runs use the typed structure reconstructed from the h-BN XPFC POC stage",
                "formation_energy.method = symmetric_pristine_reservoir_proxy uses a pristine ExTeP monolayer reference and mu_B = mu_N = E_pristine / N_atoms",
                "SW_BN_like currently applies a minimal bond-rotation-like geometric seed intended to generate local 5-7-7-5 wrong-bond motifs after ExTeP relaxation; it is a proof-of-concept implementation, not a calibrated h-BN defect model",
            ],
        }
        (case_dir / "backend_summary.json").write_text(
            json.dumps(backend_summary, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )

        return {
            "youngs_modulus": float(youngs_modulus),
            "bending_rigidity": 0.0,
            "toughness": float(toughness),
            "fracture_strength": float(fracture_strength),
        }

    return backend_callback
