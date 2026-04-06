from __future__ import annotations

import json
import os
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.spatial import cKDTree

from multiscale_modules.structure_generation.BinaryVoronoiDensityField2D import (
    BinaryVoronoiDensityField2D,
)
from multiscale_modules.structure_generation.LargeScaleVoronoiGenerator import (
    LargeScaleVoronoiGenerator,
)
from multiscale_modules.workflow.DataReader import DataReader
from multiscale_modules.xpfc.HBNXPFCModel_POC import HBNXPFCModelPOC
from multiscale_modules.xpfc.Nondimensionalizer import Nondimensionalizer
from utils.common import _shift_and_rescale_real
from utils.utils import (
    evaluate_structure_changes,
    save_binary_physical_fields_as_lammps_data,
    visualize_atoms_2d,
)


class HBNSimulation:
    """
    Minimal h-BN binary XPFC proof-of-concept simulation.

    Current scope:
    - typed atomistic input
    - binary Voronoi mapping -> (n0, eta0)
    - structural XPFC on total density n
    - chemistry field eta frozen or lightly smoothed
    - typed atomistic reconstruction using eta sign
    """

    def __init__(
        self,
        structure_file: str,
        defect_file: str,
        output_dir: str = "./output",
        simulation_overrides: dict | None = None,
    ):
        self.structure_file = structure_file
        self.defect_file = defect_file
        self.output_dir = output_dir
        self.reader = DataReader(structure_file, defect_file)
        os.makedirs(self.output_dir, exist_ok=True)

        self.GRID_PARAMS = {
            "nx_long_edge": 512,
            "boundary_method": "alpha_shape",
            "alpha_shape_scale": 0.72,
            "boundary_margin_factor": 1.0,
        }
        self.XPFC_PARAMS = {
            "X": 2.5,
            "m": 3,
            "eta": 0.25,
            "chi": 0.5,
            "r0_a0_ratio": 1.22604,
            "peak_target": 0.98,
            "mean_target": 0.18,
            "constraint_weight": 0.01,
            "a0": 1.0,
            "R": 4 * np.pi / np.sqrt(3) * 1.0,
            "eta_evolution_mode": "frozen",
            "eta_diffusivity": 0.0,
            "eta_constraint_weight": 0.0,
        }
        self.VORONOI_PARAMS = {
            "sigma_normal": 0.005,
            "sigma_defect": 0.002,
            "w_normal": 1.0,
            "w_defect": 2.5,
            "defect_radius": 0.012,
        }
        self.EVOLUTION_PARAMS = {
            "dt": 1e-7,
            "steps": 20000,
            "scheme": "semi-implicit",
            "mobility": 1.0,
            "save_every": 200,
            "verbose": True,
            "activate_C3_step": 0,
        }
        self.LAMMPS_PARAMS = {
            "boron_atom_type": 1,
            "nitrogen_atom_type": 2,
            "atom_type_masses": {1: 10.81, 2: 14.007},
            "margin": 10,
        }
        self.PLOT_PARAMS = {"figsize": (20, 20)}
        self._apply_overrides(simulation_overrides or {})

    @staticmethod
    def _update_params(target: dict, updates: dict) -> None:
        for key, value in updates.items():
            target[key] = value

    def _apply_overrides(self, overrides: dict) -> None:
        if not overrides:
            return
        self._update_params(self.GRID_PARAMS, overrides.get("grid", {}))
        self._update_params(self.XPFC_PARAMS, overrides.get("xpfc", {}))
        self._update_params(self.VORONOI_PARAMS, overrides.get("voronoi", {}))
        self._update_params(self.EVOLUTION_PARAMS, overrides.get("evolution", {}))
        self._update_params(self.LAMMPS_PARAMS, overrides.get("lammps", {}))

    def load_data(self):
        try:
            atom_records = self.reader.read_structure_atoms(include_types=True)
            if atom_records:
                atom_ids, atom_types, xs, ys, zs = zip(*atom_records)
                self.atom_ids = np.asarray(atom_ids, dtype=int)
                self.atom_types = np.asarray(atom_types, dtype=int)
                self.atoms = [(float(x), float(y), float(z)) for x, y, z in zip(xs, ys, zs)]
            else:
                raise ValueError("No typed atoms found in structure file")

            defect_path = Path(self.defect_file)
            if defect_path.exists():
                self.defects_centers = self.reader.read_defect_centers()
            else:
                self.defects_centers = []

            self.rho_surf = self.reader.compute_atomic_surface_density(margin=0)
            self.x_bounds, self.y_bounds = self.reader.compute_bounds_from_structure(margin=0)

            print(f"h-BN surface density: {self.rho_surf:.4e} atoms/Å²")
            print(
                f"Atom count: {len(self.atoms)}, unique types: {sorted(set(self.atom_types.tolist()))}, "
                f"defect centers: {len(self.defects_centers)}"
            )
            return True
        except Exception as exc:
            print(f"h-BN data load failed: {exc}")
            return False

    def visualize_atoms(self):
        try:
            visualize_atoms_2d(
                self.atoms,
                **self.PLOT_PARAMS,
                save_path=f"{self.output_dir}/atoms_2d.png",
            )
            return True
        except Exception as exc:
            print(f"h-BN atom visualization failed: {exc}")
            return False

    def nondimensionalize(self):
        try:
            self.nd = Nondimensionalizer(self.x_bounds, self.y_bounds)
            self.atoms_nd = self.nd.nondimensionalize_coords(self.atoms)
            self.Lx_nd, self.Ly_nd = self.nd.Lx_nd, self.nd.Ly_nd
            self.defects_nd = self.nd.nondimensionalize_2d(self.defects_centers)
            print(f"h-BN nondimensional extents: x=[0,{self.Lx_nd}], y=[0,{self.Ly_nd}]")
            return True
        except Exception as exc:
            print(f"h-BN nondimensionalization failed: {exc}")
            return False

    def setup_grid(self):
        self.NX = int(self.GRID_PARAMS["nx_long_edge"])
        if self.Lx_nd >= self.Ly_nd:
            self.NY = int(round(self.NX * self.Ly_nd / self.Lx_nd))
        else:
            self.NY = int(round(self.NX * self.Lx_nd / self.Ly_nd))
        self.NY += self.NY % 2
        self.dx = (
            self.Lx_nd / (self.NX - 1)
            if self.Lx_nd >= self.Ly_nd
            else self.Ly_nd / (self.NY - 1)
        )
        print(f"h-BN grid = {self.NX}x{self.NY}, dx={self.dx:.4e}")
        return True

    def compute_binary_voronoi_density(self):
        try:
            vor_gen = LargeScaleVoronoiGenerator(self.atoms_nd, scale_factor=1)
            points_nd = np.asarray(self.atoms_nd)[:, :2]
            if points_nd.shape[0] >= 4:
                tree = cKDTree(points_nd)
                dists, _ = tree.query(points_nd, k=2)
                d_nn = float(np.median(dists[:, 1]))
                alpha = float(self.GRID_PARAMS.get("alpha_shape_scale", 0.72)) / max(d_nn, 1e-6)
                margin = float(self.GRID_PARAMS.get("boundary_margin_factor", 1.0)) * d_nn
                vor_gen.create_bounding_polygon(method="alpha_shape", alpha=alpha, margin=margin)
            else:
                vor_gen.create_bounding_polygon(method="convex_hull", margin=0.0)
            vor_gen.create_clipped_voronoi_with_bounding_polygon(finite_radius=100.0)
            cell_polygons = vor_gen.export_cell_polygons(normalize=True)
            if not cell_polygons:
                raise RuntimeError("Voronoi polygons are empty after clipping")

            polygon_indices = sorted(cell_polygons.keys())
            points_for_polygons = np.asarray(self.atoms_nd)[polygon_indices]
            atom_types_for_polygons = self.atom_types[np.asarray(polygon_indices, dtype=int)]
            ordered_polygons = {
                idx: cell_polygons[point_idx]
                for idx, point_idx in enumerate(polygon_indices)
            }
            self.binary_voronoi_density = BinaryVoronoiDensityField2D(
                points_for_polygons,
                atom_types_for_polygons,
                ordered_polygons,
                nx=self.NX,
                ny=self.NY,
                defect_centers=self.defects_nd,
                strict_gaussian_norm=True,
                x_bounds=(0, self.Lx_nd),
                y_bounds=(0, self.Ly_nd),
                **self.VORONOI_PARAMS,
            )
            self.binary_voronoi_density.compute_density_fields_fast()
            self.binary_voronoi_density.visualize_total_density_field(
                save_path=f"{self.output_dir}/binary_total_density.png"
            )
            self.binary_voronoi_density.visualize_occupancy_field(
                save_path=f"{self.output_dir}/binary_occupancy_field.png"
            )
            return True
        except Exception as exc:
            print(f"h-BN binary Voronoi density failed: {exc}")
            return False

    def setup_xpfc_model(self):
        try:
            total_field = self.binary_voronoi_density.get_total_density_field()
            occupancy_field = self.binary_voronoi_density.get_occupancy_field()
            self.peak = float(total_field.max())
            self.mean = float(total_field.mean())
            n_init = _shift_and_rescale_real(
                total_field,
                mean_target=self.XPFC_PARAMS["mean_target"],
                peak_target=self.XPFC_PARAMS["peak_target"],
            )
            n_init = np.clip(n_init, 0, 1)
            n_init[n_init < 0.01] = 0.0

            occ_scale = float(np.max(np.abs(occupancy_field))) or 1.0
            eta_init = np.clip(occupancy_field / occ_scale, -1.0, 1.0)

            self.model = HBNXPFCModelPOC(
                shape=(self.NY, self.NX),
                dx=self.dx,
                n_init=n_init,
                eta_init=eta_init,
                a0=self.XPFC_PARAMS["a0"],
                R=self.XPFC_PARAMS["R"],
                X=self.XPFC_PARAMS["X"],
                m=self.XPFC_PARAMS["m"],
                eta=self.XPFC_PARAMS["eta"],
                chi=self.XPFC_PARAMS["chi"],
                r0_a0_ratio=self.XPFC_PARAMS["r0_a0_ratio"],
                morphological_constraint_weight=self.XPFC_PARAMS.get("constraint_weight", 0.01),
                vacuum_threshold_for_mask=self.XPFC_PARAMS.get("vacuum_threshold_for_mask", 0.05),
                x_bounds=(0, self.Lx_nd),
                y_bounds=(0, self.Ly_nd),
                eta_evolution_mode=str(self.XPFC_PARAMS.get("eta_evolution_mode", "frozen")),
                eta_diffusivity=float(self.XPFC_PARAMS.get("eta_diffusivity", 0.0)),
                eta_constraint_weight=float(self.XPFC_PARAMS.get("eta_constraint_weight", 0.0)),
            )
            return True
        except Exception as exc:
            print(f"h-BN XPFC model setup failed: {exc}")
            return False

    def evolve(self):
        try:
            self.initial_field = self.model.n.copy()
            self.initial_occupancy = self.model.eta.copy()
            print(f"Initial h-BN POC free energy: {self.model.free_energy():.6e}")
            self.model.evolve(**self.EVOLUTION_PARAMS)
            self.evolved_field = self.model.n.copy()
            self.evolved_occupancy = self.model.eta.copy()
            return True
        except Exception as exc:
            print(f"h-BN XPFC evolve failed: {exc}")
            return False

    def evaluate_and_visualize(self):
        try:
            evaluate_structure_changes(
                self.initial_field,
                self.evolved_field,
                title="h-BN XPFC POC Structural Evolution",
                save_path=f"{self.output_dir}/structure_changes.png",
            )
            self.model.plot_energy_evolution(save_path=f"{self.output_dir}/energy_evolution.png")
            self.model.visualize(
                "h-BN total density evolved from typed MD seed",
                save_path=f"{self.output_dir}/xpfc_evolution_total.png",
                figsize=(12, 12),
                dpi=200,
                interpolation="nearest",
            )
            self._plot_occupancy_field(
                self.model.eta,
                save_path=f"{self.output_dir}/xpfc_evolution_occupancy.png",
            )
            self.total_phi_phys = self.nd.dimensionalize_field(self.model.n, self.rho_surf)
            return True
        except Exception as exc:
            print(f"h-BN evaluate/visualize failed: {exc}")
            return False

    def _plot_occupancy_field(self, field: np.ndarray, save_path: str):
        fig, ax = plt.subplots(figsize=(10, 8), dpi=200)
        extent = [self.model.x_min, self.model.x_max, self.model.y_min, self.model.y_max]
        vmax = float(np.max(np.abs(field))) or 1.0
        im = ax.imshow(
            field,
            origin="lower",
            extent=extent,
            cmap="coolwarm",
            interpolation="nearest",
            vmin=-vmax,
            vmax=vmax,
        )
        ax.set_aspect("equal")
        ax.set_title("h-BN occupancy field eta")
        fig.colorbar(im, ax=ax, label="eta")
        fig.tight_layout()
        fig.savefig(save_path, bbox_inches="tight")
        plt.close(fig)

    def save_density_field(self):
        try:
            output_file = f"{self.output_dir}/reconstructed_from_hbn_xpfc.data"
            save_binary_physical_fields_as_lammps_data(
                total_phi_phys=self.total_phi_phys,
                occupancy_field=self.model.eta,
                model=self.model,
                x_bounds=self.x_bounds,
                y_bounds=self.y_bounds,
                output_file=output_file,
                threshold=self.total_phi_phys.mean()
                + 0.1 * (self.total_phi_phys.max() - self.total_phi_phys.min()),
                expected_atom_count=len(self.atoms),
                adaptive_peak_selection=True,
                **self.LAMMPS_PARAMS,
            )
            summary = {
                "structure_file": self.structure_file,
                "defect_file": self.defect_file,
                "output_file": output_file,
                "grid": {"nx": self.NX, "ny": self.NY, "dx": self.dx},
                "xpfc_params": self.XPFC_PARAMS,
                "evolution_params": self.EVOLUTION_PARAMS,
            }
            Path(f"{self.output_dir}/hbn_xpfc_poc_summary.json").write_text(
                json.dumps(summary, indent=2, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
            return True
        except Exception as exc:
            print(f"h-BN save_density_field failed: {exc}")
            return False

    def run(self):
        steps = [
            (self.load_data, "load typed data"),
            (self.nondimensionalize, "nondimensionalize"),
            (self.visualize_atoms, "visualize atoms"),
            (self.setup_grid, "setup grid"),
            (self.compute_binary_voronoi_density, "compute binary Voronoi density"),
            (self.setup_xpfc_model, "setup h-BN XPFC POC model"),
            (self.evolve, "evolve"),
            (self.evaluate_and_visualize, "evaluate and visualize"),
            (self.save_density_field, "save reconstructed typed data"),
        ]
        for func, name in steps:
            print(f"\nExecuting h-BN XPFC step: {name}")
            if not func():
                print(f"Step failed: {name}")
                return False
        return True
