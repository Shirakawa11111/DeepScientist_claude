#!/usr/bin/env python3
from __future__ import annotations

import argparse
import datetime as dt
import json
import shlex
from pathlib import Path

import damask
import numpy as np
import yaml

from damask_template_helpers import (
    REQUIRED_MECHANICAL_OUTPUTS,
    REQUIRED_PLASTIC_OUTPUTS,
    build_orientation_material_field,
    _merge_unique,
    _sample_axes_rotation,
    format_direction_label,
    make_case_id,
    save_yaml,
    write_manifest,
)


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Generate a DAMASK single-crystal Cu case from a structured config")
    p.add_argument("--config", required=True)
    p.add_argument("--out-root")
    p.add_argument("--stamp")
    p.add_argument("--emit", choices=["path", "json", "shell"], default="path")
    return p.parse_args()


def load_config(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    if not isinstance(data, dict):
        raise ValueError("case config must be a YAML mapping")
    return data


def require(cfg: dict, path: str):
    node = cfg
    for key in path.split("."):
        if not isinstance(node, dict) or key not in node:
            raise KeyError(f"Missing required config field: {path}")
        node = node[key]
    return node


def build_material_config(cfg: dict, quats: np.ndarray) -> damask.ConfigMaterial:
    material_cfg = cfg["material"]
    phase_name = material_cfg.get("phase_name", "Cu")
    homog_name = material_cfg.get("homogenization_name", "SX")
    lattice = material_cfg.get("lattice", "cF")
    mechanical_output = _merge_unique(material_cfg.get("mechanical_output", []), REQUIRED_MECHANICAL_OUTPUTS)
    plastic_output = _merge_unique(material_cfg.get("plastic_output", []), REQUIRED_PLASTIC_OUTPUTS)

    phase = {
        phase_name: {
            "lattice": lattice,
            "rho": float(material_cfg.get("rho", 8960.0)),
            "mechanical": {
                "output": mechanical_output,
                "elastic": dict(material_cfg["elastic"]),
                "plastic": dict(material_cfg["plastic"]),
            },
        }
    }
    phase[phase_name]["mechanical"]["plastic"]["output"] = plastic_output

    homogenization = {
        homog_name: {
            "N_constituents": 1,
            "mechanical": {"type": material_cfg.get("homogenization_mechanical_type", "pass")},
        }
    }
    quats = np.asarray(quats, dtype=float)
    if quats.ndim != 2 or quats.shape[1] != 4:
        raise ValueError("resolved orientation array must have shape (n_materials, 4)")
    n_materials = int(quats.shape[0])

    return damask.ConfigMaterial(homogenization=homogenization, phase=phase).material_add(
        homogenization=[homog_name] * n_materials,
        phase=[phase_name] * n_materials,
        O=quats,
        v=np.ones(n_materials, dtype=float),
    )


def build_loadcase(cfg: dict) -> damask.LoadcaseGrid:
    load_cfg = cfg["load"]
    cycles = int(load_cfg["cycles"])
    if cycles < 1:
        raise ValueError("load.cycles must be >= 1")
    steps = load_cfg["steps"]
    if not isinstance(steps, list) or not steps:
        raise ValueError("load.steps must be a non-empty list")

    loadsteps = []
    for _ in range(cycles):
        for step in steps:
            loadsteps.append(
                {
                    "boundary_conditions": step["boundary_conditions"],
                    "discretization": step["discretization"],
                    "f_out": int(step["f_out"]),
                }
            )
    return damask.LoadcaseGrid(
        solver={"mechanical": load_cfg.get("solver_mechanical", "spectral_basic")},
        loadstep=loadsteps,
    )


def build_numerics(cfg: dict) -> dict:
    numerics = cfg.get("numerics", {})
    if not numerics:
        numerics = {"grid": {"mechanical": {"N_iter_max": 300}}}
    return {"solver": numerics}


def main() -> None:
    args = parse_args()
    config_path = Path(args.config).resolve()
    cfg = load_config(config_path)

    case_cfg = cfg.setdefault("case", {})
    geometry = cfg["geometry"]
    orientation = cfg["orientation"]
    material = cfg["material"]
    load = cfg["load"]
    post = cfg.setdefault("postprocess", {})

    case_name = case_cfg.get("name", "cu_single")
    local_root = Path(args.out_root or case_cfg.get("local_root", config_path.parent / "runs")).resolve()
    stamp = args.stamp or dt.datetime.now().strftime("%Y%m%d_%H%M%S")

    cells = [int(v) for v in geometry["cells"]]
    size_um = [float(v) for v in geometry["size_um"]]
    origin_um = [float(v) for v in geometry.get("origin_um", [0.0, 0.0, 0.0])]
    if len(cells) != 3 or len(size_um) != 3 or len(origin_um) != 3:
        raise ValueError("geometry.cells, geometry.size_um, geometry.origin_um must have 3 values")
    if any(v < 1 for v in cells):
        raise ValueError("geometry.cells values must be >= 1")

    lattice = material.get("lattice", orientation.get("lattice", "cF"))
    quat, derived_axes = _sample_axes_rotation(lattice, orientation["sample_axes_crystal"])
    rd_label = format_direction_label(orientation["sample_axes_crystal"].get("RD", np.round(derived_axes["RD"]).astype(int)))
    material_ids, material_quats, perturbation_resolved = build_orientation_material_field(
        quat,
        cells,
        orientation.get("perturbation"),
    )

    case_id = make_case_id(case_name, cells, int(load["cycles"]), stamp)
    case_dir = local_root / case_id
    case_dir.mkdir(parents=True, exist_ok=False)

    geom = damask.GeomGrid(
        material=material_ids,
        size=np.asarray(size_um, dtype=float) * 1.0e-6,
        origin=np.asarray(origin_um, dtype=float) * 1.0e-6,
        comments=["Generated by damask-cu-cyclic-grid-template"],
    )
    geom.save(case_dir / "geometry.vti", compress=True)

    build_material_config(cfg, material_quats).save(case_dir / "material.yaml")
    save_yaml(case_dir / "numerics.yaml", build_numerics(cfg))
    build_loadcase(cfg).save(case_dir / "load.yaml")

    post.setdefault("font_family", "Arial")
    post.setdefault("slice_axis", "y")
    post.setdefault("loading_direction_label", rd_label)
    hyst = post.setdefault("hysteresis", {})
    hyst.setdefault("strain_source", "F")
    hyst.setdefault("stress_source", "P")
    hyst.setdefault("component", [0, 0])
    hyst.setdefault("strain_measure", "engineering")
    hyst.setdefault("stress_unit", "MPa")

    runtime = {
        "remote_host": case_cfg.get("remote_host", "rc@192.168.196.40"),
        "remote_root": case_cfg.get("remote_root", "/home/rc/BO/Multi-physcial-coupled-field/sim"),
        "omp_threads": int(case_cfg.get("omp_threads", 128)),
        "cpu_offset": int(case_cfg.get("cpu_offset", 0)),
        "damask_grid_bin": case_cfg.get("damask_grid_bin", "/home/rc/anaconda3/envs/damask302/bin/DAMASK_grid"),
    }

    cfg["orientation"]["lattice"] = lattice
    cfg["orientation"]["quaternion"] = [float(v) for v in quat]
    cfg["orientation"]["derived_sample_axes_crystal_unit"] = derived_axes
    cfg["orientation"]["perturbation_resolved"] = perturbation_resolved
    cfg["postprocess"] = post
    cfg["runtime"] = runtime

    save_yaml(case_dir / "case_config.yaml", cfg)

    manifest = {
        "case_id": case_id,
        "jobname": case_id,
        "local_case_dir": str(case_dir),
        "cells": cells,
        "size_um": size_um,
        "origin_um": origin_um,
        "cycles": int(load["cycles"]),
        "substeps_per_cycle": len(load["steps"]),
        "material_count": int(material_quats.shape[0]),
        "material_grid": perturbation_resolved["material_grid"],
        "orientation_perturbation_enabled": bool(perturbation_resolved["enabled"]),
        "remote_host": runtime["remote_host"],
        "remote_root": runtime["remote_root"],
        "omp_threads": runtime["omp_threads"],
        "cpu_offset": runtime["cpu_offset"],
        "damask_grid_bin": runtime["damask_grid_bin"],
        "loading_direction_label": post["loading_direction_label"],
        "slice_axis": post["slice_axis"],
    }
    write_manifest(case_dir / "case_manifest.json", manifest)

    if args.emit == "path":
        print(case_dir)
    elif args.emit == "json":
        print(json.dumps(manifest, ensure_ascii=False))
    else:
        print(f"LOCAL_CASE_DIR={shlex.quote(str(case_dir))}")
        print(f"CASE_ID={shlex.quote(case_id)}")
        print(f"JOBNAME={shlex.quote(case_id)}")
        print(f"REMOTE_HOST={shlex.quote(runtime['remote_host'])}")
        print(f"REMOTE_ROOT={shlex.quote(runtime['remote_root'])}")
        print(f"OMP_THREADS={runtime['omp_threads']}")
        print(f"CPU_OFFSET={runtime['cpu_offset']}")
        print(f"DAMASK_GRID_BIN={shlex.quote(runtime['damask_grid_bin'])}")


if __name__ == "__main__":
    main()
