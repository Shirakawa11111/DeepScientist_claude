from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterable, Literal

import networkx as nx
import numpy as np
from scipy.optimize import minimize


Orientation = Literal["down", "up"]
LayoutMode = Literal["y_column", "diagonal"]


@dataclass(frozen=True)
class CenterEntry:
    center: int
    partner: int
    x: float
    y: float


@dataclass(frozen=True)
class TemplateStep:
    center: int
    partner: int
    removed_edges: tuple[tuple[int, int], ...]
    added_edges: tuple[tuple[int, int], ...]
    changed_nodes: tuple[int, ...]


class Explicit57BoundaryBuilder:
    """
    Reusable builder for no-atom-deletion explicit 5/7 boundary segments.

    Current validated behavior:
    - preserves atom count
    - supports same-orientation chain construction
    - tends to produce `5-7-7-5`-like local motifs after minimization
      rather than isolated single `5-7` pairs
    """

    def __init__(self, structure: np.ndarray, a_cc: float = 1.421):
        self.structure = np.asarray(structure, dtype=float).copy()
        self.a_cc = float(a_cc)
        self.graph = self.build_neighbor_graph(self.structure, self.a_cc)
        self.columns = self.collect_center_entries(self.structure, self.a_cc)

    @staticmethod
    def build_neighbor_graph(structure: np.ndarray, a_cc: float) -> nx.Graph:
        g = nx.Graph()
        for i in range(len(structure)):
            g.add_node(i)
        cutoff = 1.5 * a_cc
        for i in range(len(structure)):
            for j in range(i + 1, len(structure)):
                if np.linalg.norm(structure[i, :2] - structure[j, :2]) < cutoff:
                    g.add_edge(i, j)
        return g

    @staticmethod
    def collect_center_entries(structure: np.ndarray, a_cc: float) -> dict[float, list[CenterEntry]]:
        g = Explicit57BoundaryBuilder.build_neighbor_graph(structure, a_cc)
        columns: dict[float, list[CenterEntry]] = {}
        for i in g.nodes():
            if g.degree(i) != 3:
                continue
            neighbors = list(g.neighbors(i))
            if not all(g.degree(n) == 3 for n in neighbors):
                continue
            same_y = [
                n for n in neighbors
                if np.isclose(structure[n, 1], structure[i, 1], atol=1e-1)
            ]
            if len(same_y) != 1:
                continue
            x_key = round(float(structure[i, 0]), 6)
            columns.setdefault(x_key, []).append(
                CenterEntry(
                    center=i,
                    partner=int(same_y[0]),
                    x=float(structure[i, 0]),
                    y=float(structure[i, 1]),
                )
            )
        for entries in columns.values():
            entries.sort(key=lambda item: item.y)
        return columns

    def available_columns(self) -> list[float]:
        return sorted(self.columns.keys())

    def select_column(self, column_selection: Any = "center") -> float:
        available = self.available_columns()
        if column_selection == "center":
            return available[len(available) // 2]
        if isinstance(column_selection, int):
            return available[column_selection]
        target = float(column_selection)
        return min(available, key=lambda col: abs(col - target))

    def select_y_column_entries(
        self,
        column_selection: Any = "center",
        start_index: int = 0,
        num_defects: int = 1,
        center_stride: int = 4,
    ) -> list[CenterEntry]:
        target_column = self.select_column(column_selection)
        entries = self.columns[target_column]
        return entries[start_index::center_stride][:num_defects]

    def select_diagonal_entries(
        self,
        base_column_index: int,
        neighbor_column_index: int,
        skip: int = 3,
        num_defects: int = 7,
    ) -> list[CenterEntry]:
        xs = self.available_columns()
        entries_a = self.columns[xs[base_column_index]]
        entries_b = self.columns[xs[neighbor_column_index]]

        alt: list[CenterEntry] = []
        ia = 0
        ib = 0
        use_a = True
        while ia < len(entries_a) and ib < len(entries_b) and len(alt) < 100:
            if use_a:
                alt.append(entries_a[ia])
                ia += 1
            else:
                alt.append(entries_b[ib])
                ib += 1
            use_a = not use_a
        return alt[::skip][:num_defects]

    def build_template(self, entry: CenterEntry, orientation: Orientation = "down") -> TemplateStep:
        center = entry.center
        partner = entry.partner

        left_neighbors = sorted(
            [n for n in self.graph.neighbors(center) if n != partner],
            key=lambda idx: self.structure[idx, 1],
        )
        right_neighbors = sorted(
            [n for n in self.graph.neighbors(partner) if n != center],
            key=lambda idx: self.structure[idx, 1],
        )
        left_down, left_up = left_neighbors[0], left_neighbors[1]
        right_down, right_up = right_neighbors[0], right_neighbors[1]

        if orientation == "down":
            outer_candidates = [
                n
                for n in self.graph.neighbors(left_down)
                if n != center and np.isclose(self.structure[n, 1], self.structure[left_down, 1], atol=1e-1)
            ]
            if not outer_candidates:
                raise RuntimeError("No lower outer candidate for explicit 5/7 template.")
            outer = min(
                outer_candidates,
                key=lambda idx: self.structure[left_down, 0] - self.structure[idx, 0],
            )
            removed_edges = ((outer, left_down), (center, partner))
            added_edges = ((outer, center), (left_down, partner))
            changed_nodes = (outer, left_down, left_up, center, partner, right_down, right_up)
        else:
            outer_candidates = [
                n
                for n in self.graph.neighbors(left_up)
                if n != center and np.isclose(self.structure[n, 1], self.structure[left_up, 1], atol=1e-1)
            ]
            if not outer_candidates:
                raise RuntimeError("No upper outer candidate for explicit 5/7 template.")
            outer = min(
                outer_candidates,
                key=lambda idx: self.structure[left_up, 0] - self.structure[idx, 0],
            )
            removed_edges = ((outer, left_up), (center, partner))
            added_edges = ((outer, center), (left_up, partner))
            changed_nodes = (left_down, outer, left_up, center, partner, right_down, right_up)

        return TemplateStep(
            center=center,
            partner=partner,
            removed_edges=tuple(tuple(edge) for edge in removed_edges),
            added_edges=tuple(tuple(edge) for edge in added_edges),
            changed_nodes=tuple(sorted(changed_nodes)),
        )

    def _optimize_local_coordinates(
        self,
        structure: np.ndarray,
        target_graph: nx.Graph,
        changed_nodes: list[int],
    ) -> np.ndarray:
        coords = structure.copy()
        movable = sorted(changed_nodes)
        movable_index = {node: idx for idx, node in enumerate(movable)}
        x0 = np.array([coords[node, axis] for node in movable for axis in range(2)], dtype=float)

        affected_edges = sorted(
            {
                tuple(sorted((u, v)))
                for node in movable
                for u, v in target_graph.edges(node)
            }
        )
        removed_edges = sorted(
            {
                tuple(sorted((u, v)))
                for node in movable
                for u, v in self.graph.edges(node)
                if not target_graph.has_edge(u, v)
            }
        )

        def unpack(vec: np.ndarray) -> dict[int, np.ndarray]:
            return {
                node: vec[2 * idx : 2 * idx + 2]
                for node, idx in movable_index.items()
            }

        def pos(node: int, cur: dict[int, np.ndarray]) -> np.ndarray:
            return cur[node] if node in cur else coords[node, :2]

        def objective(vec: np.ndarray) -> float:
            cur = unpack(vec)
            loss = 0.0

            for u, v in affected_edges:
                dist = np.linalg.norm(pos(u, cur) - pos(v, cur))
                loss += 20.0 * (dist - self.a_cc) ** 2

            for u, v in removed_edges:
                dist = np.linalg.norm(pos(u, cur) - pos(v, cur))
                if dist < 1.8 * self.a_cc:
                    loss += 30.0 * (1.8 * self.a_cc - dist) ** 2

            for node in movable:
                loss += 0.2 * np.sum((cur[node] - coords[node, :2]) ** 2)

            for i, u in enumerate(movable):
                pu = pos(u, cur)
                for v in movable[i + 1 :]:
                    if tuple(sorted((u, v))) in affected_edges:
                        continue
                    pv = pos(v, cur)
                    dist = np.linalg.norm(pu - pv)
                    if dist < 0.9 * self.a_cc:
                        loss += 50.0 * (0.9 * self.a_cc - dist) ** 2

            return loss

        result = minimize(objective, x0, method="L-BFGS-B")
        cur = unpack(result.x if result.success else x0)
        optimized = coords.copy()
        for node, p in cur.items():
            optimized[node, :2] = p
        return optimized

    def apply_templates(
        self,
        entries: Iterable[CenterEntry],
        orientation: Orientation = "down",
    ) -> tuple[np.ndarray, np.ndarray, list[TemplateStep]]:
        templates = [self.build_template(entry, orientation=orientation) for entry in entries]

        changed_sets = [set(t.changed_nodes) for t in templates]
        for i in range(len(changed_sets)):
            for j in range(i + 1, len(changed_sets)):
                if changed_sets[i] & changed_sets[j]:
                    raise RuntimeError(
                        f"Explicit 57 patches overlap between defects {i} and {j}; increase spacing."
                    )

        target_graph = self.graph.copy()
        for template in templates:
            target_graph.remove_edges_from(template.removed_edges)
            target_graph.add_edges_from(template.added_edges)

        optimized = self.structure.copy()
        for template in templates:
            optimized = self._optimize_local_coordinates(
                optimized,
                target_graph,
                list(template.changed_nodes),
            )

        centers = np.asarray(
            [
                [
                    (self.structure[t.center, 0] + self.structure[t.partner, 0]) / 2.0,
                    self.structure[t.center, 1],
                    0.0,
                ]
                for t in templates
            ]
        )
        return optimized, centers, templates


def build_explicit_57_boundary(
    structure: np.ndarray,
    a_cc: float = 1.421,
    layout: LayoutMode = "y_column",
    orientation: Orientation = "down",
    **kwargs: Any,
) -> tuple[np.ndarray, np.ndarray, list[TemplateStep]]:
    builder = Explicit57BoundaryBuilder(structure, a_cc=a_cc)
    if layout == "y_column":
        entries = builder.select_y_column_entries(
            column_selection=kwargs.get("column_selection", "center"),
            start_index=kwargs.get("start_index", 0),
            num_defects=kwargs.get("num_defects", 1),
            center_stride=kwargs.get("center_stride", 4),
        )
    else:
        entries = builder.select_diagonal_entries(
            base_column_index=kwargs["base_column_index"],
            neighbor_column_index=kwargs["neighbor_column_index"],
            skip=kwargs.get("skip", 3),
            num_defects=kwargs.get("num_defects", 7),
        )
    return builder.apply_templates(entries, orientation=orientation)
