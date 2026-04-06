# EdgeTypeAdjuster
import numpy as np
from rw_lab.lammps_data import Atom
import networkx as nx


class EdgeTypeAdjuster:
    def __init__(self, graphene_structure, edge_types, boundary_limits):
        self.graphene_structure = (
            graphene_structure  # 石墨烯的原子坐标数组，字典格式，键为 atom_id
        )
        self.edge_types = edge_types  # 每个边界的边缘类型 ('zigzag' 或 'armchair')
        self.boundary_limits = boundary_limits  # 各边界的限制值 {'top': y_max, 'bottom': y_min, 'left': x_min, 'right': x_max}
        self.edge_atoms = self.identify_edge_atoms()  # 识别边界上的原子

    def identify_edge_atoms(self):
        """
        识别处于边界上的原子。
        """
        edge_atoms = {"top_bottom": [], "left_right": []}
        for atom_id, atom in self.graphene_structure.items():
            x, y, z = atom.position
            if y >= self.boundary_limits["top"] or y <= self.boundary_limits["bottom"]:
                edge_atoms["top_bottom"].append(atom_id)
            if x <= self.boundary_limits["left"] or x >= self.boundary_limits["right"]:
                edge_atoms["left_right"].append(atom_id)
        return edge_atoms

    def adjust_edges(self):
        """
        调整处于边界上的原子排列方式。
        """
        for edge, atom_ids in self.edge_atoms.items():
            if (
                edge == "top_bottom"
                and self.edge_types["top"] == self.edge_types["bottom"]
            ):
                if self.edge_types["top"] == "zigzag":
                    new_positions = self.make_gs_zigzag(
                        len(atom_ids), 1, 1.42, 3.0
                    )  # 使用zigzag边缘生成新坐标
                elif self.edge_types["top"] == "armchair":
                    new_positions = self.make_gs_armchair(
                        len(atom_ids), 1, 1.42, 3.0
                    )  # 使用armchair边缘生成新坐标
                else:
                    continue
            elif (
                edge == "left_right"
                and self.edge_types["left"] == self.edge_types["right"]
            ):
                if self.edge_types["left"] == "zigzag":
                    new_positions = self.make_gs_zigzag(
                        len(atom_ids), 1, 1.42, 3.0
                    )  # 使用zigzag边缘生成新坐标
                elif self.edge_types["left"] == "armchair":
                    new_positions = self.make_gs_armchair(
                        len(atom_ids), 1, 1.42, 3.0
                    )  # 使用armchair边缘生成新坐标
                else:
                    continue
            else:
                continue

            for i, atom_id in enumerate(atom_ids):
                x, y, z = new_positions[i]
                atom = self.graphene_structure[atom_id]
                self.graphene_structure[atom_id] = Atom(atom_id, atom.type, (x, y, z))
        return self.graphene_structure

    def make_gs_zigzag(self, n, ny, acc, a):
        """
        生成 Zigzag 边缘的原子排列。
        """
        nx = n
        p = np.zeros((nx * ny, 3))
        for j in range(ny // 2):
            for i in range(nx):
                if i == 0 and j == 0:
                    p[0, :] = 0.0
                elif i == 0 and j % 2 == 0:
                    p[i + nx * j, :] = [0.0, p[i + nx * (j - 1), 1] + acc, 0.0]
                elif i == 0 and j % 2 == 1:
                    p[i + nx * j, :] = [0.0, p[i + nx * (j - 1), 1] + 2 * acc, 0.0]
                elif i % 2 == 0 and j % 2 == 0:
                    p[i + nx * j, :] = [
                        p[i - 1, 0] + a / 2.0,
                        p[(i - 1) + nx * j, 1] - acc / 2.0,
                        p[0, 2],
                    ]
                elif i % 2 == 0 and j % 2 == 1:
                    p[i + nx * j, :] = [
                        p[i - 1, 0] + a / 2.0,
                        p[(i - 1) + nx * j, 1] + acc / 2.0,
                        p[0, 2],
                    ]
                elif i % 2 == 1 and j % 2 == 0:
                    p[i + nx * j, :] = [
                        p[i - 1, 0] + a / 2.0,
                        p[(i - 1) + nx * j, 1] + acc / 2.0,
                        p[0, 2],
                    ]
                elif i % 2 == 1 and j % 2 == 1:
                    p[i + nx * j, :] = [
                        p[i - 1, 0] + a / 2.0,
                        p[(i - 1) + nx * j, 1] - acc / 2.0,
                        p[0, 2],
                    ]
        return p

    def make_gs_armchair(self, n, ny, acc, a):
        """
        生成 Armchair 边缘的原子排列。
        """
        nx = 2 * n
        p = np.zeros((nx * ny, 3))
        for j in range(ny):
            for i in range(nx):
                if i == 0 and j == 0:
                    p[i, :] = 0.0
                elif i % 4 == 0 and j == 0:
                    p[i, :] = [p[i - 1, 0] + acc, p[i - 1, 1], p[0, 2]]
                elif i % 4 == 1 and j == 0:
                    p[i, :] = [p[i - 1, 0] + acc / 2.0, p[i - 1, 1] + a / 2.0, p[0, 2]]
                elif i % 4 == 2 and j == 0:
                    p[i, :] = [p[i - 1, 0] + acc, p[i - 1, 1], p[0, 2]]
                elif i % 4 == 3 and j == 0:
                    p[i, :] = [p[i - 1, 0] + acc / 2.0, p[i - 1, 1] - a / 2.0, p[0, 2]]
                else:
                    p[i + nx * j, :] = [
                        p[i + nx * (j - 1), 0],
                        p[i + nx * (j - 1), 1] + a,
                        p[0, 2],
                    ]
        return p

    def build_neighbor_graph(self):
        """
        根据当前 graphene_structure 生成邻接图（networkx.Graph）。
        使用距离阈值（1.5 * 1.42）判断原子间是否成键。
        """
        neighbor_graph = nx.Graph()
        for atom_id, atom in self.graphene_structure.items():
            neighbor_graph.add_node(atom_id, pos=atom.position[:2])
        max_distance = 1.5 * 1.42
        for atom_id1, atom1 in self.graphene_structure.items():
            for atom_id2, atom2 in self.graphene_structure.items():
                if atom_id1 < atom_id2:
                    distance = np.linalg.norm(
                        np.array(atom1.position[:2]) - np.array(atom2.position[:2])
                    )
                    if distance < max_distance:
                        neighbor_graph.add_edge(atom_id1, atom_id2)
        return neighbor_graph

    def get_bonds(self):
        """
        返回 bonds 字典，用于 LAMMPS data 文件。
        格式：{bond_id: (bond_type, atom1_id, atom2_id)}，其中 atom_id 从 1 开始。
        """
        neighbor_graph = self.build_neighbor_graph()
        bonds = {}
        bond_id = 1
        for i, j in neighbor_graph.edges():
            bonds[bond_id] = (1, i, j)
            bond_id += 1
        return bonds
