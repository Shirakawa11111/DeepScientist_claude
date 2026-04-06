from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from typing import Any

import numpy as np
from scipy.optimize import minimize
from scipy.spatial import cKDTree

from .MaterialStructureDesigner import MaterialStructureDesigner


@dataclass(frozen=True)
class ArmchairTiltBoundaryMetadata:
    misorientation_deg: float
    half_rotation_deg: float
    interface_angle_deg: float
    repeat_length: float
    repeat_vector: tuple[float, float]
    repeat_indices_left: tuple[int, int]
    repeat_indices_right: tuple[int, int]
    dx_shift: float
    dy_shift: float
    overlap_buffer: float
    prune_cutoff: float
    bond_cutoff: float
    score: float
    atom_count: int
    interface_x: float
    degree_histogram: dict[int, int]
    interior_degree_histogram: dict[int, int]
    interface_degree_histogram: dict[int, int]


class ArmchairTiltBoundaryBuilder:
    """
    Bicrystal builder for symmetric armchair tilt grain boundaries in graphene.

    Current implementation constructs two graphene grains rotated by +/- theta/2
    and searches a relative translation that maximizes 3-coordination across
    the stitched interface. It is designed as a grain-boundary constructor,
    not a local defect patcher.
    """

    def __init__(
        self,
        lattice_param: float = 1.421,
        cell_numbers: tuple[int, int] = (30, 30),
        misorientation_deg: float = 21.8,
        margin_cells: int = 8,
        interface_angle_deg: float | None = None,
        overlap_buffer: float | None = None,
        prune_cutoff: float | None = None,
        bond_cutoff: float | None = None,
    ):
        self.a_cc = float(lattice_param)
        self.cell_numbers = cell_numbers
        self.misorientation_deg = float(misorientation_deg)
        self.half_rotation_deg = self.misorientation_deg / 2.0
        self.margin_cells = int(margin_cells)

        self.overlap_buffer = float(overlap_buffer or (2.2 * self.a_cc))
        self.prune_cutoff = float(prune_cutoff or (0.82 * self.a_cc))
        self.bond_cutoff = float(bond_cutoff or (1.58 * self.a_cc))

        reference_designer = MaterialStructureDesigner(
            lattice_param=self.a_cc,
            cell_numbers=(2, 2),
        )
        self.a1 = reference_designer.a1[:2].copy()
        self.a2 = reference_designer.a2[:2].copy()

        target_designer = MaterialStructureDesigner(
            lattice_param=self.a_cc,
            cell_numbers=cell_numbers,
        )
        self.target_box = target_designer.get_box_bounds()
        self.target_lx = float(self.target_box[0][1] - self.target_box[0][0])
        self.target_ly = float(self.target_box[1][1] - self.target_box[1][0])
        self.interface_x = self.target_lx / 2.0
        self.interface_center = np.array([self.target_lx / 2.0, self.target_ly / 2.0], dtype=float)

        source_designer = MaterialStructureDesigner(
            lattice_param=self.a_cc,
            cell_numbers=(
                cell_numbers[0] + 2 * self.margin_cells,
                cell_numbers[1] + 2 * self.margin_cells,
            ),
        )
        source = source_designer.get_structure().copy()

        x_offset = self.margin_cells * 3.0 * self.a_cc
        y_offset = self.margin_cells * np.sqrt(3.0) * self.a_cc
        source[:, 0] -= x_offset
        source[:, 1] -= y_offset

        self.crop_center = self.interface_center.copy()
        self.rotation_left = self._rotation_matrix(+self.half_rotation_deg)
        self.rotation_right = self._rotation_matrix(-self.half_rotation_deg)
        (
            self.repeat_vector,
            self.repeat_indices_left,
            self.repeat_indices_right,
        ) = self._search_repeat_vector()
        self.repeat_length = float(np.linalg.norm(self.repeat_vector))

        if interface_angle_deg is None:
            self.interface_angle_deg = float(np.degrees(np.arctan2(self.repeat_vector[1], self.repeat_vector[0])))
        else:
            self.interface_angle_deg = float(interface_angle_deg)
        theta_i = np.deg2rad(self.interface_angle_deg)
        self.interface_tangent = np.array([np.cos(theta_i), np.sin(theta_i)], dtype=float)
        self.interface_normal = np.array([-np.sin(theta_i), np.cos(theta_i)], dtype=float)

        self.left_source = self._rotate_points(source, +self.half_rotation_deg)
        self.right_source = self._rotate_points(source, -self.half_rotation_deg)

    @staticmethod
    def _rotation_matrix(angle_deg: float) -> np.ndarray:
        theta = np.deg2rad(angle_deg)
        return np.array(
            [[np.cos(theta), -np.sin(theta)], [np.sin(theta), np.cos(theta)]],
            dtype=float,
        )

    def _rotate_points(self, points: np.ndarray, angle_deg: float) -> np.ndarray:
        rotation = self._rotation_matrix(angle_deg)
        rotated = points.copy()
        shifted = rotated[:, :2] - self.crop_center
        rotated[:, :2] = shifted @ rotation.T + self.crop_center
        return rotated

    def _search_repeat_vector(self, max_index: int = 8) -> tuple[np.ndarray, tuple[int, int], tuple[int, int]]:
        best: tuple[float, np.ndarray, tuple[int, int], tuple[int, int]] | None = None
        for i in range(-max_index, max_index + 1):
            for j in range(-max_index, max_index + 1):
                if i == 0 and j == 0:
                    continue
                vec_left = self.rotation_left @ (i * self.a1 + j * self.a2)
                len_left = np.linalg.norm(vec_left)
                if len_left < 1e-8:
                    continue
                for k in range(-max_index, max_index + 1):
                    for l in range(-max_index, max_index + 1):
                        if k == 0 and l == 0:
                            continue
                        vec_right = self.rotation_right @ (k * self.a1 + l * self.a2)
                        if np.dot(vec_left, vec_right) < 0:
                            vec_right = -vec_right
                        len_right = np.linalg.norm(vec_right)
                        if len_right < 1e-8:
                            continue

                        cosang = np.dot(vec_left, vec_right) / (len_left * len_right)
                        cosang = float(np.clip(cosang, -1.0, 1.0))
                        angular_error = float(np.arccos(cosang))
                        length_error = abs(len_left - len_right)
                        if angular_error > np.deg2rad(0.3):
                            continue

                        avg = 0.5 * (vec_left + vec_right)
                        score = angular_error * 500.0 + length_error * 25.0 + 0.05 * len_left
                        if best is None or score < best[0]:
                            best = (score, avg, (i, j), (k, l))

        if best is None:
            raise RuntimeError("Failed to find a commensurate repeat vector for the armchair tilt GB.")
        _, avg, left_idx, right_idx = best
        return avg, left_idx, right_idx

    def _project_to_interface_frame(self, points: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        rel = points[:, :2] - self.interface_center
        tangential = rel @ self.interface_tangent
        normal = rel @ self.interface_normal
        return tangential, normal

    def _crop_grains(self, dx_shift: float, dy_shift: float) -> tuple[np.ndarray, np.ndarray]:
        right = self.right_source.copy()
        right[:, 0] += dx_shift
        right[:, 1] += dy_shift

        left_t, left_n = self._project_to_interface_frame(self.left_source)
        right_t, right_n = self._project_to_interface_frame(right)

        left_mask = (
            (self.left_source[:, 0] >= 0.0)
            & (self.left_source[:, 0] <= self.target_lx)
            & (self.left_source[:, 1] >= 0.0)
            & (self.left_source[:, 1] <= self.target_ly)
            & (left_n <= self.overlap_buffer)
            & (np.abs(left_t) <= 0.5 * self.target_ly + 2.0 * self.overlap_buffer)
        )
        right_mask = (
            (right[:, 0] >= 0.0)
            & (right[:, 0] <= self.target_lx)
            & (right[:, 1] >= 0.0)
            & (right[:, 1] <= self.target_ly)
            & (right_n >= -self.overlap_buffer)
            & (np.abs(right_t) <= 0.5 * self.target_ly + 2.0 * self.overlap_buffer)
        )
        return self.left_source[left_mask], right[right_mask]

    def _merge_grains(self, dx_shift: float, dy_shift: float) -> tuple[np.ndarray, np.ndarray]:
        left_atoms, right_atoms = self._crop_grains(dx_shift, dy_shift)
        merged = np.vstack([left_atoms, right_atoms])
        grain_labels = np.concatenate(
            [
                np.zeros(len(left_atoms), dtype=int),
                np.ones(len(right_atoms), dtype=int),
            ]
        )

        tree = cKDTree(merged[:, :2])
        pairs = sorted(tree.query_pairs(self.prune_cutoff))
        remove: set[int] = set()
        for i, j in pairs:
            if i in remove or j in remove:
                continue
            # Prefer keeping atoms closer to the interface to preserve the GB core.
            di = abs(merged[i, 0] - self.interface_x)
            dj = abs(merged[j, 0] - self.interface_x)
            remove.add(i if di > dj else j)

        keep = np.array([idx for idx in range(len(merged)) if idx not in remove], dtype=int)
        return merged[keep], grain_labels[keep]

    def _extract_repeat_cell(
        self,
        structure: np.ndarray,
        grain_labels: np.ndarray,
    ) -> tuple[np.ndarray, np.ndarray]:
        tangential, _ = self._project_to_interface_frame(structure)
        mask = (tangential >= -0.5 * self.repeat_length) & (tangential < 0.5 * self.repeat_length)
        return structure[mask], grain_labels[mask]

    def _tile_repeat_cell(self, repeat_cell: np.ndarray) -> np.ndarray:
        tangent_extent = abs(self.target_lx * self.interface_tangent[0]) + abs(self.target_ly * self.interface_tangent[1])
        n_tiles = int(np.ceil(tangent_extent / self.repeat_length)) + 4
        tiled = []
        for shift_idx in range(-n_tiles, n_tiles + 1):
            shifted = repeat_cell.copy()
            shifted[:, 0] += shift_idx * self.repeat_vector[0]
            shifted[:, 1] += shift_idx * self.repeat_vector[1]
            tiled.append(shifted)
        all_points = np.vstack(tiled)

        mask = (
            (all_points[:, 0] >= 0.0)
            & (all_points[:, 0] <= self.target_lx)
            & (all_points[:, 1] >= 0.0)
            & (all_points[:, 1] <= self.target_ly)
        )
        cropped = all_points[mask]
        tree = cKDTree(cropped[:, :2])
        pairs = sorted(tree.query_pairs(self.prune_cutoff))
        remove: set[int] = set()
        for i, j in pairs:
            if i in remove or j in remove:
                continue
            remove.add(j)
        keep = np.array([idx for idx in range(len(cropped)) if idx not in remove], dtype=int)
        result = cropped[keep]
        order = np.lexsort((result[:, 1], result[:, 0]))
        return result[order]

    def _build_greedy_graph(self, structure: np.ndarray) -> tuple[list[tuple[int, int]], np.ndarray]:
        tree = cKDTree(structure[:, :2])
        candidate_pairs = []
        for i, j in tree.query_pairs(self.bond_cutoff):
            distance = float(np.linalg.norm(structure[i, :2] - structure[j, :2]))
            candidate_pairs.append((distance, i, j))
        candidate_pairs.sort()

        degree = np.zeros(len(structure), dtype=int)
        edges: list[tuple[int, int]] = []
        for _, i, j in candidate_pairs:
            if degree[i] >= 3 or degree[j] >= 3:
                continue
            edges.append((i, j))
            degree[i] += 1
            degree[j] += 1
        return edges, degree

    def _summarize_candidate(
        self,
        structure: np.ndarray,
        grain_labels: np.ndarray,
    ) -> tuple[float, dict[int, int], dict[int, int], dict[int, int]]:
        edges, degree = self._build_greedy_graph(structure)

        edge_margin = 2.0 * self.a_cc
        interior_mask = (
            (structure[:, 0] > edge_margin)
            & (structure[:, 0] < self.target_lx - edge_margin)
            & (structure[:, 1] > edge_margin)
            & (structure[:, 1] < self.target_ly - edge_margin)
        )
        rel = structure[:, :2] - self.interface_center
        interface_distance = np.abs(rel @ self.interface_normal)
        interface_mask = interior_mask & (interface_distance < 3.0 * self.a_cc)

        cross_edges = sum(1 for i, j in edges if grain_labels[i] != grain_labels[j])
        score = (
            int(np.sum((degree == 3) & interior_mask))
            + 5 * int(np.sum((degree == 3) & interface_mask))
            + 0.75 * cross_edges
            - 6 * int(np.sum((degree < 2) & interface_mask))
            - 2 * int(np.sum((degree < 2) & interior_mask))
        )

        return (
            float(score),
            dict(Counter(int(x) for x in degree.tolist())),
            dict(Counter(int(x) for x in degree[interior_mask].tolist())),
            dict(Counter(int(x) for x in degree[interface_mask].tolist())),
        )

    def _optimize_interface_coordinates(self, structure: np.ndarray) -> np.ndarray:
        optimized = structure.copy()
        edges, _ = self._build_greedy_graph(optimized)
        adjacency: dict[int, set[int]] = {idx: set() for idx in range(len(optimized))}
        for i, j in edges:
            adjacency[i].add(j)
            adjacency[j].add(i)

        movable = sorted(
            idx
            for idx in range(len(optimized))
            if abs(np.dot(optimized[idx, :2] - self.interface_center, self.interface_normal)) < 3.0 * self.a_cc
        )
        for idx in list(movable):
            movable.extend(adjacency[idx])
        movable = sorted(set(movable))
        if not movable:
            return optimized

        movable_index = {node: pos for pos, node in enumerate(movable)}
        x0 = np.array([optimized[node, axis] for node in movable for axis in range(2)], dtype=float)

        edge_set = {tuple(sorted((i, j))) for i, j in edges}
        movable_tree = cKDTree(optimized[movable, :2])
        repulsion_pairs = [
            (movable[i], movable[j])
            for i, j in movable_tree.query_pairs(1.15 * self.a_cc)
            if tuple(sorted((movable[i], movable[j]))) not in edge_set
        ]

        def unpack(vec: np.ndarray) -> dict[int, np.ndarray]:
            return {
                node: vec[2 * idx : 2 * idx + 2]
                for node, idx in movable_index.items()
            }

        def pos(node: int, current: dict[int, np.ndarray]) -> np.ndarray:
            return current[node] if node in current else optimized[node, :2]

        def objective(vec: np.ndarray) -> float:
            current = unpack(vec)
            loss = 0.0

            for i, j in edges:
                distance = np.linalg.norm(pos(i, current) - pos(j, current))
                loss += 25.0 * (distance - self.a_cc) ** 2

            for i, j in repulsion_pairs:
                distance = np.linalg.norm(pos(i, current) - pos(j, current))
                if distance < 0.9 * self.a_cc:
                    loss += 40.0 * (0.9 * self.a_cc - distance) ** 2

            for node in movable:
                distance = abs(np.dot(optimized[node, :2] - self.interface_center, self.interface_normal))
                weight = 0.1 if distance < 2.5 * self.a_cc else 0.25
                loss += weight * np.sum((current[node] - optimized[node, :2]) ** 2)

            return float(loss)

        result = minimize(
            objective,
            x0,
            method="L-BFGS-B",
            options={"maxiter": 80, "maxfun": 12000},
        )
        current = unpack(result.x if result.success else x0)
        for node, position in current.items():
            optimized[node, :2] = position
        return optimized

    def build(
        self,
        dx_values: np.ndarray | None = None,
        dy_values: np.ndarray | None = None,
        optimize_interface: bool = True,
    ) -> tuple[np.ndarray, ArmchairTiltBoundaryMetadata]:
        row_spacing = np.sqrt(3.0) * self.a_cc
        if dx_values is None:
            dx_values = np.linspace(-1.2 * self.a_cc, 1.2 * self.a_cc, 13)
        if dy_values is None:
            dy_values = np.linspace(-2.0 * row_spacing, 2.0 * row_spacing, 33)

        best_result: tuple[float, float, float, np.ndarray, dict[int, int], dict[int, int], dict[int, int]] | None = None
        for dx_shift in dx_values:
            for dy_shift in dy_values:
                merged, grain_labels = self._merge_grains(float(dx_shift), float(dy_shift))
                score, degree_hist, interior_hist, interface_hist = self._summarize_candidate(
                    merged,
                    grain_labels,
                )
                if best_result is None or score > best_result[0]:
                    best_result = (
                        score,
                        float(dx_shift),
                        float(dy_shift),
                        merged,
                        degree_hist,
                        interior_hist,
                        interface_hist,
                    )

        if best_result is None:
            raise RuntimeError("Failed to build armchair tilt boundary candidate.")

        score, dx_shift, dy_shift, merged, degree_hist, interior_hist, interface_hist = best_result
        repeat_cell, repeat_labels = self._extract_repeat_cell(merged, np.zeros(len(merged), dtype=int))
        tiled = self._tile_repeat_cell(repeat_cell)
        optimized = self._optimize_interface_coordinates(tiled) if optimize_interface else tiled.copy()
        optimized[:, 2] = 0.0

        metadata = ArmchairTiltBoundaryMetadata(
            misorientation_deg=self.misorientation_deg,
            half_rotation_deg=self.half_rotation_deg,
            interface_angle_deg=self.interface_angle_deg,
            repeat_length=self.repeat_length,
            repeat_vector=(float(self.repeat_vector[0]), float(self.repeat_vector[1])),
            repeat_indices_left=self.repeat_indices_left,
            repeat_indices_right=self.repeat_indices_right,
            dx_shift=dx_shift,
            dy_shift=dy_shift,
            overlap_buffer=self.overlap_buffer,
            prune_cutoff=self.prune_cutoff,
            bond_cutoff=self.bond_cutoff,
            score=float(score),
            atom_count=int(len(optimized)),
            interface_x=float(self.interface_x),
            degree_histogram=degree_hist,
            interior_degree_histogram=interior_hist,
            interface_degree_histogram=interface_hist,
        )
        return optimized, metadata


def build_armchair_tilt_21p8_boundary(
    lattice_param: float = 1.421,
    cell_numbers: tuple[int, int] = (30, 30),
    **kwargs: Any,
) -> tuple[np.ndarray, ArmchairTiltBoundaryMetadata]:
    builder = ArmchairTiltBoundaryBuilder(
        lattice_param=lattice_param,
        cell_numbers=cell_numbers,
        misorientation_deg=21.8,
        **kwargs,
    )
    return builder.build()
