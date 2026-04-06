from __future__ import annotations

import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import fftconvolve


class BinaryVoronoiDensityField2D:
    """
    Minimal binary extension of the current scalar Voronoi density mapper.

    Outputs:
    - total density field: rho_B + rho_N
    - boron density field
    - nitrogen density field
    - occupancy field: rho_B - rho_N

    Current assumptions:
    - atom type ids are passed explicitly
    - all atoms share the same geometric Voronoi partition
    - chemistry enters only through species-separated deposition, not through
      species-specific kernels
    """

    def __init__(
        self,
        points,
        atom_types,
        cell_polygons: dict,
        *,
        nx=512,
        ny=512,
        sigma_normal=0.03,
        sigma_defect=0.01,
        w_normal=1.0,
        w_defect=2.0,
        defect_centers=None,
        defect_radius=0.02,
        strict_gaussian_norm=False,
        boron_type: int = 1,
        nitrogen_type: int = 2,
        x_bounds,
        y_bounds,
    ):
        self.points = np.asarray(points)
        if self.points.shape[1] > 2:
            self.points = self.points[:, :2]
        self.atom_types = np.asarray(atom_types, dtype=int)
        if self.points.shape[0] != self.atom_types.shape[0]:
            raise ValueError("points and atom_types must have the same length")

        self.polygons = cell_polygons
        self.cell_areas = np.array([poly.area for poly in cell_polygons.values()], dtype=float)
        if len(self.cell_areas) != len(self.points):
            raise ValueError("cell_polygons must align one-to-one with points")
        self.avg_area = float(self.cell_areas.mean()) if len(self.cell_areas) else 1.0

        self.x_min, self.x_max = x_bounds
        self.y_min, self.y_max = y_bounds
        self.nx, self.ny = int(nx), int(ny)
        self.x = np.linspace(self.x_min, self.x_max, self.nx)
        self.y = np.linspace(self.y_min, self.y_max, self.ny)
        self.X, self.Y = np.meshgrid(self.x, self.y, indexing="xy")
        self.grid_step_x = (self.x_max - self.x_min) / (self.nx - 1)
        self.grid_step_y = (self.y_max - self.y_min) / (self.ny - 1)

        self.sigma_n, self.sigma_d = sigma_normal, sigma_defect
        self.w_n, self.w_d = w_normal, w_defect
        self.defect_centers = defect_centers or []
        self.defect_radius = defect_radius
        self.strict_gaussian_norm = strict_gaussian_norm

        self.boron_type = int(boron_type)
        self.nitrogen_type = int(nitrogen_type)

        self.total_density_field = np.zeros((self.ny, self.nx), dtype=np.float32)
        self.boron_density_field = np.zeros((self.ny, self.nx), dtype=np.float32)
        self.nitrogen_density_field = np.zeros((self.ny, self.nx), dtype=np.float32)
        self.occupancy_field = np.zeros((self.ny, self.nx), dtype=np.float32)
        self._computed = False

    def _chi(self, x, y):
        for dc in self.defect_centers:
            if np.hypot(x - dc[0], y - dc[1]) < self.defect_radius:
                return 1.0
        return 0.0

    def _distribute_cic_with_boundary_check(self, rho, points, weights):
        fx = (points[:, 0] - self.x_min) / self.grid_step_x
        fy = (points[:, 1] - self.y_min) / self.grid_step_y
        valid_mask = (
            (fx >= 0)
            & (fx <= self.nx - 1)
            & (fy >= 0)
            & (fy <= self.ny - 1)
        )
        if not np.any(valid_mask):
            return rho

        fx, fy = fx[valid_mask], fy[valid_mask]
        weights = weights[valid_mask]
        ix0, iy0 = np.floor(fx).astype(int), np.floor(fy).astype(int)
        wx, wy = fx - ix0, fy - iy0
        boundary_mask = (
            (ix0 >= 0)
            & (ix0 < self.nx - 1)
            & (iy0 >= 0)
            & (iy0 < self.ny - 1)
        )

        if np.any(boundary_mask):
            ix0_in, iy0_in = ix0[boundary_mask], iy0[boundary_mask]
            wx_in, wy_in = wx[boundary_mask], wy[boundary_mask]
            weights_in = weights[boundary_mask]
            np.add.at(rho, (iy0_in, ix0_in), weights_in * (1 - wx_in) * (1 - wy_in))
            np.add.at(rho, (iy0_in, ix0_in + 1), weights_in * wx_in * (1 - wy_in))
            np.add.at(rho, (iy0_in + 1, ix0_in), weights_in * (1 - wx_in) * wy_in)
            np.add.at(rho, (iy0_in + 1, ix0_in + 1), weights_in * wx_in * wy_in)

        edge_mask = ~boundary_mask
        if np.any(edge_mask):
            ix_edge = np.clip(np.round(fx[edge_mask]).astype(int), 0, self.nx - 1)
            iy_edge = np.clip(np.round(fy[edge_mask]).astype(int), 0, self.ny - 1)
            weights_edge = weights[edge_mask]
            np.add.at(rho, (iy_edge, ix_edge), weights_edge)
        return rho

    def _create_gaussian_kernel(self, sigma):
        sigma = max(float(sigma), 0.5 * min(self.grid_step_x, self.grid_step_y))
        sigma_px_x = sigma / self.grid_step_x
        sigma_px_y = sigma / self.grid_step_y
        x = np.arange(self.nx) - self.nx // 2
        y = np.arange(self.ny) - self.ny // 2
        Xk, Yk = np.meshgrid(x, y, indexing="xy")
        gk = np.exp(-(Xk**2 / (2 * sigma_px_x**2) + Yk**2 / (2 * sigma_px_y**2)))
        gk /= gk.sum()
        return gk

    def _normalize_density_field(self, density_field, target_count: int):
        grid_area = self.grid_step_x * self.grid_step_y
        current_total = density_field.sum() * grid_area
        if current_total > 0 and target_count > 0:
            density_field *= target_count / current_total
        return density_field

    def compute_density_fields_fast(self):
        atom_sigmas = np.zeros(len(self.points), dtype=float)
        atom_weights = np.zeros(len(self.points), dtype=float)

        for idx, center in enumerate(self.points):
            chi = self._chi(*center)
            sigma = self.sigma_n + chi * (self.sigma_d - self.sigma_n)
            sigma *= np.sqrt(self.cell_areas[idx] / self.avg_area)
            sigma = max(float(sigma), 0.5 * min(self.grid_step_x, self.grid_step_y))
            w = self.w_n + chi * (self.w_d - self.w_n)
            atom_sigmas[idx] = sigma
            atom_weights[idx] = w

        unique_sigmas, group_indices = np.unique(
            np.round(atom_sigmas / (self.grid_step_x * 0.001)),
            return_inverse=True,
        )
        unique_sigmas = unique_sigmas * (self.grid_step_x * 0.001)

        total_field = np.zeros((self.ny, self.nx), dtype=np.float64)
        boron_field = np.zeros((self.ny, self.nx), dtype=np.float64)
        nitrogen_field = np.zeros((self.ny, self.nx), dtype=np.float64)

        boron_mask_all = self.atom_types == self.boron_type
        nitrogen_mask_all = self.atom_types == self.nitrogen_type

        for group_id, sigma_group in enumerate(unique_sigmas):
            group_mask = group_indices == group_id
            if not np.any(group_mask):
                continue

            group_points = self.points[group_mask]
            group_weights = atom_weights[group_mask]
            rho_group_total = np.zeros((self.ny, self.nx), dtype=np.float64)
            rho_group_total = self._distribute_cic_with_boundary_check(
                rho_group_total, group_points, group_weights
            )

            boron_group_mask = group_mask & boron_mask_all
            nitrogen_group_mask = group_mask & nitrogen_mask_all

            rho_group_b = np.zeros((self.ny, self.nx), dtype=np.float64)
            if np.any(boron_group_mask):
                rho_group_b = self._distribute_cic_with_boundary_check(
                    rho_group_b,
                    self.points[boron_group_mask],
                    atom_weights[boron_group_mask],
                )

            rho_group_n = np.zeros((self.ny, self.nx), dtype=np.float64)
            if np.any(nitrogen_group_mask):
                rho_group_n = self._distribute_cic_with_boundary_check(
                    rho_group_n,
                    self.points[nitrogen_group_mask],
                    atom_weights[nitrogen_group_mask],
                )

            gk = self._create_gaussian_kernel(sigma_group)
            total_field += fftconvolve(rho_group_total, gk, mode="same")
            if np.any(boron_group_mask):
                boron_field += fftconvolve(rho_group_b, gk, mode="same")
            if np.any(nitrogen_group_mask):
                nitrogen_field += fftconvolve(rho_group_n, gk, mode="same")

        total_field = self._normalize_density_field(total_field, len(self.points))
        boron_field = self._normalize_density_field(
            boron_field,
            int(np.sum(boron_mask_all)),
        )
        nitrogen_field = self._normalize_density_field(
            nitrogen_field,
            int(np.sum(nitrogen_mask_all)),
        )

        self.total_density_field = total_field.astype(np.float32)
        self.boron_density_field = boron_field.astype(np.float32)
        self.nitrogen_density_field = nitrogen_field.astype(np.float32)
        self.occupancy_field = (self.boron_density_field - self.nitrogen_density_field).astype(
            np.float32
        )
        self._computed = True

    def get_total_density_field(self):
        return self.total_density_field

    def get_boron_density_field(self):
        return self.boron_density_field

    def get_nitrogen_density_field(self):
        return self.nitrogen_density_field

    def get_occupancy_field(self):
        return self.occupancy_field

    def visualize_total_density_field(self, figsize=(10, 8), save_path=None):
        if not self._computed:
            raise RuntimeError("Please compute density fields first")
        fig, ax = plt.subplots(figsize=figsize)
        extent = [self.x.min(), self.x.max(), self.y.min(), self.y.max()]
        im = ax.imshow(
            self.total_density_field.T,
            origin="lower",
            extent=extent,
            cmap="binary_r",
            interpolation="nearest",
        )
        ax.set_aspect("equal", adjustable="box")
        ax.set_title("Binary Voronoi Total Density")
        plt.colorbar(im, ax=ax, label="density")
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches="tight")
            plt.close(fig)
        else:
            plt.show()

    def visualize_occupancy_field(self, figsize=(10, 8), save_path=None):
        if not self._computed:
            raise RuntimeError("Please compute density fields first")
        fig, ax = plt.subplots(figsize=figsize)
        extent = [self.x.min(), self.x.max(), self.y.min(), self.y.max()]
        vmax = float(np.max(np.abs(self.occupancy_field))) or 1.0
        im = ax.imshow(
            self.occupancy_field.T,
            origin="lower",
            extent=extent,
            cmap="coolwarm",
            interpolation="nearest",
            vmin=-vmax,
            vmax=vmax,
        )
        ax.set_aspect("equal", adjustable="box")
        ax.set_title("Binary Voronoi Occupancy Field (B-N)")
        plt.colorbar(im, ax=ax, label="occupancy")
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches="tight")
            plt.close(fig)
        else:
            plt.show()
