import numpy as np
import networkx as nx


class MaterialStructureDesigner:
    def __init__(self, lattice_param=1.421, cell_numbers=(30, 30), box_dimensions=None):
        self.a_cc = lattice_param  # 碳-碳键长
        self.a1, self.a2 = self.calculate_lattice_vectors()  # 晶格向量
        self.basis = self.calculate_basis_atoms()  # 基元原子的坐标
        self.nx, self.ny = cell_numbers  # x 和 y 方向的晶胞数量
        if box_dimensions is None:
            self.box_dimensions = self.calculate_box_dimensions()  # 模拟盒子尺寸
        else:
            self.box_dimensions = box_dimensions
        self.structure = self.generate_structure()  # 生成结构

    def calculate_lattice_vectors(self):
        """
        计算晶格向量。
        """
        a1 = np.array([3 * self.a_cc, 0, 0])  # x 方向
        a2 = np.array([0, np.sqrt(3) * self.a_cc, 0])  # y 方向
        return a1, a2

    def calculate_basis_atoms(self):
        """
        计算基元原子的坐标。
        """
        basis = [
            np.array([0, 0, 0]),
            np.array([self.a_cc, 0, 0]),
            np.array([1.5 * self.a_cc, 0.5 * np.sqrt(3) * self.a_cc, 0]),
            np.array([2.5 * self.a_cc, 0.5 * np.sqrt(3) * self.a_cc, 0]),
        ]
        return basis

    def calculate_box_dimensions(self):
        """
        计算模拟盒子的边界尺寸。
        """
        xlo = 0.0
        xhi = self.nx * self.a1[0]  # x 方向长度
        ylo = 0.0
        yhi = self.ny * self.a2[1]  # y 方向长度
        zlo = -10.0
        zhi = 10.0  # z 方向，可以根据需要调整
        return (xlo, xhi, ylo, yhi, zlo, zhi)

    def generate_structure(self):
        """
        根据晶格参数和晶胞数量生成材料结构。
        """
        atoms = []
        for i in range(self.nx):
            for j in range(self.ny):
                for basis_atom in self.basis:
                    position = i * self.a1 + j * self.a2 + basis_atom
                    atoms.append(position)
        return np.array(atoms)

    def get_box_bounds(self):
        """
        返回模拟盒子的边界尺寸。
        """
        xlo, xhi, ylo, yhi, zlo, zhi = self.box_dimensions
        return (xlo, xhi), (ylo, yhi), (zlo, zhi)

    def get_structure(self):
        """
        返回生成的材料结构的原子坐标。
        """
        return self.structure

    def build_neighbor_graph(self):
        """
        根据当前结构生成邻接图（networkx.Graph）。
        使用距离阈值（1.5 * self.a_cc）判断原子间是否成键。
        """
        neighbor_graph = nx.Graph()
        num_atoms = self.structure.shape[0]
        for i in range(num_atoms):
            neighbor_graph.add_node(i, pos=self.structure[i, :2])
        max_distance = 1.5 * self.a_cc
        for i in range(num_atoms):
            for j in range(i + 1, num_atoms):
                distance = np.linalg.norm(self.structure[i, :2] - self.structure[j, :2])
                if distance < max_distance:
                    neighbor_graph.add_edge(i, j)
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
            bonds[bond_id] = (1, i + 1, j + 1)
            bond_id += 1
        return bonds
