# ============================================================
# 1. 数据读取类
# ============================================================
class DataReader:
    def __init__(self, structure_file, defect_file):
        """
        structure_file: 包含结构原子坐标的文件路径，文件内数据格式假设为：
            标题行（可选）
            后续每行包含原子编号、原子类型及 x, y, z 坐标（以空格或其他分隔符分隔）
        defect_file: 包含缺陷中心原子坐标的文件路径，文件内数据格式假设为：
            每行包含缺陷原子坐标的 x, y 值（例如：x y）
        """
        self.structure_file = structure_file
        self.defect_file = defect_file

    def read_structure_atoms(self, include_types: bool = False):
        atoms = []
        with open(self.structure_file, "r") as file:
            lines = file.readlines()

        found_atoms_section = False
        for line in lines:
            stripped = line.strip()

            # 跳过空行或注释行
            if not stripped or stripped.startswith("#"):
                continue

            # 判断是否是 "Atoms" 段落开始
            if stripped.startswith("Atoms"):
                found_atoms_section = True
                continue

            # 如果尚未进入 "Atoms" 段落，就不读取
            if not found_atoms_section:
                continue

            # 一旦进入 "Atoms" 段落，才解析坐标
            parts = stripped.split()
            if len(parts) >= 5:
                try:
                    atom_id = int(parts[0])
                    atom_type = int(parts[1])
                    x, y, z = map(float, parts[2:5])
                    if include_types:
                        atoms.append((atom_id, atom_type, x, y, z))
                    else:
                        atoms.append((x, y, z))
                except ValueError:
                    continue
            else:
                # 如果遇到空行或别的段落，就可以 break 结束
                # 或者根据你的文件结构再灵活处理
                break

        return atoms

    def read_structure_atom_types(self):
        """
        读取结构中的原子类型编号，返回列表 [type_id, ...]。
        """
        atom_records = self.read_structure_atoms(include_types=True)
        return [record[1] for record in atom_records]

    def read_defect_centers(self):
        """
        读取缺陷中心原子坐标，返回列表 [(x, y), ...]
        假设每行数据包含缺陷中心的 x, y 坐标（以空格分隔）
        """
        defect_centers = []
        with open(self.defect_file, "r") as file:
            for line in file:
                stripped = line.strip()
                if not stripped or stripped.startswith("#"):
                    continue
                parts = stripped.split()
                if len(parts) >= 2:
                    try:
                        x, y = map(float, parts[:2])
                        defect_centers.append((x, y))
                    except ValueError:
                        continue
        return defect_centers

    def compute_bounds_from_structure(self, margin=0.05):
        """
        根据结构原子坐标计算实际结构的 x 和 y 边界。
        margin: 添加到边界的相对余量（例如 0.05 表示边界扩展 5%）。
        返回：(x_bounds, y_bounds)，其中 x_bounds = (x_min, x_max)，y_bounds = (y_min, y_max)
        """
        atoms = self.read_structure_atoms()
        if not atoms:
            raise ValueError("未能读取到任何结构原子坐标。")
        # 提取 x 和 y 坐标
        xs = [atom[0] for atom in atoms]
        ys = [atom[1] for atom in atoms]
        x_min, x_max = min(xs), max(xs)
        y_min, y_max = min(ys), max(ys)

        # 根据边界范围添加一定余量
        x_range = x_max - x_min
        y_range = y_max - y_min
        x_min -= margin * x_range
        x_max += margin * x_range
        y_min -= margin * y_range
        y_max += margin * y_range

        return (x_min, x_max), (y_min, y_max)

    def compute_atomic_surface_density(self, margin=0.0) -> float:
        """
        计算结构在 XY 平面上的原子面密度（atoms / Å²）。
        margin:  在计算边界时额外加的相对余量。
        """
        atoms = self.read_structure_atoms()
        if not atoms:
            raise ValueError("没有读取到任何原子，无法计算面密度。")

        # 得到物理坐标范围
        (x_min, x_max), (y_min, y_max) = self.compute_bounds_from_structure(margin)
        area = (x_max - x_min) * (y_max - y_min)  # Å²

        # 原子面密度 = 原子总数 / 面积
        return len(atoms) / area
