# ============================================================
# 3. Voronoi 图构建与可视化类
# ============================================================
import json
import os
import subprocess
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple
import numpy as np
import matplotlib.pyplot as plt
from scipy.spatial import Delaunay, KDTree
from shapely.geometry import MultiPoint, MultiLineString
from shapely.ops import polygonize, unary_union
# from multiscale_modules.xpfc.GrapheneXPFCModel import GrapheneXPFCModel  # 避免循环导入
from rw_lab.lammps_data import Atom, AtomType, LammpsData, SimBox
import trimesh

from scipy.ndimage import maximum_filter
from scipy.ndimage import uniform_filter

from skimage.metrics import structural_similarity as ssim
from skimage.metrics import mean_squared_error

import sys
import os
sys.path.append(os.path.dirname(__file__))
from common import _shift_and_rescale_real


def alpha_shape(points, alpha):
    """
    计算一组点的 Alpha Shape（凹壳），用于构造边界多边形。

    参数:
      points: 可迭代的点集合，每个点为 (x, y) 元组。
      alpha: Alpha 值，控制边界细节程度。较小的值捕捉更多局部凹陷。

    返回:
      shapely.geometry.Polygon 或 MultiPolygon，表示点集的凹壳。
    """
    if len(points) < 4:
        return MultiPoint(list(points)).convex_hull

    coords = np.array(list(points))
    tri = Delaunay(coords)

    edges = []
    # 遍历三角形
    for ia, ib, ic in tri.simplices:
        pa = coords[ia]
        pb = coords[ib]
        pc = coords[ic]
        # 计算三角形各边长
        a = np.linalg.norm(pb - pa)
        b = np.linalg.norm(pc - pb)
        c = np.linalg.norm(pa - pc)
        s = (a + b + c) / 2.0
        # 三角形面积（海伦公式）
        area = np.sqrt(s * (s - a) * (s - b) * (s - c))
        # 避免面积为零的情况
        if area == 0:
            circum_r = np.inf
        else:
            circum_r = a * b * c / (4.0 * area)
        # 保留那些外接圆半径小于 1/alpha 的三角形边
        if circum_r < 1.0 / alpha:
            edges.append((tuple(pa), tuple(pb)))
            edges.append((tuple(pb), tuple(pc)))
            edges.append((tuple(pc), tuple(pa)))

    m = MultiLineString(edges)
    triangles = list(polygonize(m))
    concave_hull = unary_union(triangles)
    return concave_hull


# -----------------------------------------------------------------------------
# XPFC class
# -----------------------------------------------------------------------------


def visualize_atoms_2d(atoms, figsize=(40, 30), save_path=None):
    """
    可视化二维原子坐标
    atoms: 原子坐标列表 [(x, y, z), ...]
    """
    _, ax = plt.subplots(figsize=figsize)
    ax.scatter(
        [atom[0] for atom in atoms],
        [atom[1] for atom in atoms],
        color="blue",
        label="原子坐标",
    )
    ax.set_aspect("equal")
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    ax.set_title("二维原子坐标")
    plt.legend()

    if save_path:
        plt.savefig(save_path)
        plt.close()
    else:
        plt.show()
        plt.close()


def generate_random_initial_field(
    shape: Tuple[int, int],
    mean_target: float = 0.3,
    peak_target: float = 0.7,
    noise_level: float = 0.05,
) -> np.ndarray:
    """
    生成平滑的高斯随机初始密度场。

    Parameters
    ----------
    shape : (ny, nx)
        生成场的尺寸。
    mean_target : float
        目标均值。
    peak_target : float
        目标峰值。
    noise_level : float
        添加的轻微噪声幅度（相对于peak_target）。

    Returns
    -------
    n_init : np.ndarray
        初始密度场。
    """
    ny, nx = shape
    field = np.random.normal(0.0, 1.0, (ny, nx))
    field = _shift_and_rescale_real(field, mean_target, peak_target)
    field += noise_level * (np.random.rand(ny, nx) - 0.5)
    field = np.clip(field, 0, 1)  # 防止数值溢出
    return field


def evaluate_structure_changes(
    initial_field, evolved_field, title="Structure Evolution Analysis", save_path=None
):
    """
    Evaluate and visualize the structural changes between initial and evolved density fields.

    Args:
        initial_field (np.ndarray): Initial density field
        evolved_field (np.ndarray): Evolved density field
        title (str): Title for the analysis
        save_path (str, optional): Path to save the comparison plots
    """
    # Calculate data range for SSIM
    data_range = max(
        np.max(initial_field) - np.min(initial_field),
        np.max(evolved_field) - np.min(evolved_field),
    )
    # Calculate metrics
    ssim_value = ssim(initial_field, evolved_field, data_range=data_range)
    rmse = np.sqrt(mean_squared_error(initial_field, evolved_field))

    # Calculate difference map
    diff_map = evolved_field - initial_field

    # Create a figure with subplots
    fig, axes = plt.subplots(2, 2, figsize=(15, 12))
    fig.suptitle(title, fontsize=16)

    # Plot initial field
    im0 = axes[0, 0].imshow(initial_field, cmap="viridis")
    axes[0, 0].set_title("Initial Structure")
    plt.colorbar(im0, ax=axes[0, 0])

    # Plot evolved field
    im1 = axes[0, 1].imshow(evolved_field, cmap="viridis")
    axes[0, 1].set_title("Evolved Structure")
    plt.colorbar(im1, ax=axes[0, 1])

    # Plot difference map
    im2 = axes[1, 0].imshow(diff_map, cmap="RdBu_r")
    axes[1, 0].set_title("Difference Map")
    plt.colorbar(im2, ax=axes[1, 0])

    # Plot histogram of differences
    axes[1, 1].hist(diff_map.flatten(), bins=50)
    axes[1, 1].set_title("Distribution of Changes")
    axes[1, 1].set_xlabel("Change in Density")
    axes[1, 1].set_ylabel("Frequency")

    # Add metrics as text
    metrics_text = f"SSIM: {ssim_value:.4f}\nRMSE: {rmse:.4f}"
    axes[1, 1].text(
        0.05,
        0.95,
        metrics_text,
        transform=axes[1, 1].transAxes,
        verticalalignment="top",
        bbox=dict(boxstyle="round", facecolor="white", alpha=0.8),
    )

    plt.tight_layout()

    if save_path:
        plt.savefig(save_path)
        plt.close(fig)
    else:
        plt.show()
        plt.close(fig)

    return {"ssim": ssim_value, "rmse": rmse, "diff_map": diff_map}


def analyze_local_changes(initial_field, evolved_field, window_size=10):
    """
    Analyze local structural changes using sliding window approach.

    Args:
        initial_field (np.ndarray): Initial density field
        evolved_field (np.ndarray): Evolved density field
        window_size (int): Size of the sliding window

    Returns:
        dict: Dictionary containing local change metrics
    """
    # Calculate local changes
    diff_map = evolved_field - initial_field

    # Calculate local statistics
    local_mean = uniform_filter(diff_map, size=window_size)
    local_std = np.sqrt(uniform_filter(diff_map**2, size=window_size) - local_mean**2)

    # Find regions with significant changes
    significant_changes = np.abs(diff_map) > 2 * local_std

    return {
        "local_mean": local_mean,
        "local_std": local_std,
        "significant_changes": significant_changes,
    }


def generate_bonds(coords: np.ndarray, cutoff: float) -> list:
    """
    生成所有在cutoff距离内的原子对（bond）。

    Args:
        coords (np.ndarray): (N, 3) 原子坐标
        cutoff (float): 邻接阈值（单位与coords一致）

    Returns:
        list: [(i, j), ...] 原子对索引
    """
    tree = KDTree(coords)
    pairs = tree.query_pairs(r=cutoff)
    return list(pairs)


def write_scad(
    coords: np.ndarray,
    bonds: list,
    atom_radius: float,
    bond_radius: float,
    filename: str,
) -> None:
    """
    输出OpenSCAD文件，包含球体和bond。

    Args:
        coords (np.ndarray): (N, 3) 原子坐标
        bonds (list): [(i, j), ...] 原子对索引
        atom_radius (float): 球体半径
        bond_radius (float): bond圆柱半径
        filename (str): 输出文件名
    Returns:
        None
    """

    def scad_sphere(x, y, z, r):
        return f"translate([{x:.3f}, {y:.3f}, {z:.3f}]) sphere(r={r:.3f}, $fn=16);\n"

    def scad_cylinder(p1, p2, r):
        # Step 1: 计算向量和长度
        v = np.array(p2) - np.array(p1)
        h = np.linalg.norm(v)
        if h == 0:
            return ""
        # Step 2: 计算旋转轴和角度
        v_norm = v / h
        z_axis = np.array([0, 0, 1])
        axis = np.cross(z_axis, v_norm)
        angle = np.degrees(np.arccos(np.dot(z_axis, v_norm)))
        # Step 3: 生成SCAD代码
        rot = ""
        if np.linalg.norm(axis) > 1e-6:
            rot = f"rotate(a={angle:.3f}, v=[{axis[0]:.3f}, {axis[1]:.3f}, {axis[2]:.3f}]) "
        return f"translate([{p1[0]:.3f}, {p1[1]:.3f}, {p1[2]:.3f}]) {rot}cylinder(h={h:.3f}, r={r:.3f}, $fn=16, center=false);\n"

    with open(filename, "w") as f:
        f.write("// Generated by density_to_scad.py\n")
        for x, y, z in coords:
            f.write(scad_sphere(x, y, z, atom_radius))
        for i, j in bonds:
            f.write(scad_cylinder(coords[i], coords[j], bond_radius))


def create_sphere(center, radius, fn=48):
    sphere = trimesh.creation.icosphere(subdivisions=4, radius=radius)
    sphere.apply_translation(center)
    return sphere


def create_cylinder(start, end, radius, atom_radius, fn=48):
    v = np.array(end) - np.array(start)
    h = np.linalg.norm(v)
    if h == 0:
        return None
    direction = v / h
    # 让bond端点插入球体内部10%半径
    shrink = min(atom_radius * 1.1, h * 0.49)
    new_start = start + direction * shrink
    new_end = end - direction * shrink
    v2 = new_end - new_start
    h2 = np.linalg.norm(v2)
    if h2 <= 0:
        return None
    cylinder = trimesh.creation.cylinder(radius=radius, height=h2, sections=fn)
    T = trimesh.geometry.align_vectors([0, 0, 1], v2 / h2)
    cylinder.apply_transform(T)
    cylinder.apply_translation(new_start)
    return cylinder


def write_stl(coords, bonds, atom_radius, bond_radius, filename, fn=48):
    meshes = []
    for c in coords:
        meshes.append(create_sphere(c, atom_radius, fn=fn))
    for i, j in bonds:
        cyl = create_cylinder(coords[i], coords[j], bond_radius, atom_radius, fn=fn)
        if cyl is not None:
            meshes.append(cyl)
    combined = trimesh.util.concatenate(meshes)
    combined.export(filename)
    print(f"STL文件已生成: {filename}")


def physical_field_to_lammps_data(
    phi_phys: np.ndarray,
    model,  # GrapheneXPFCModel
    x_bounds: tuple[float, float],
    y_bounds: tuple[float, float],
    threshold: float,
    atom_type: int = 1,
    mass: float = 12.0,
    margin: float = 0,
    expected_atom_count: Optional[int] = None,
    adaptive_peak_selection: bool = True,
    atom_type_masses: Optional[Dict[int, float]] = None,
    atom_type_assignments: Optional[Sequence[int]] = None,
) -> LammpsData:
    # 1. 峰值检测
    neigh = maximum_filter(phi_phys, size=3, mode="wrap")
    peak_mask = phi_phys == neigh
    peak_i, peak_j = np.nonzero(peak_mask)
    if peak_i.size == 0:
        raise ValueError("No local maxima detected in reconstructed density field")

    peak_values = phi_phys[peak_i, peak_j]
    above_threshold = peak_values > threshold

    if expected_atom_count is not None and adaptive_peak_selection:
        target_count = max(1, int(expected_atom_count))
        order = np.argsort(peak_values)[::-1]
        keep_count = min(target_count, len(order))
        selected = order[:keep_count]
        i_idx = peak_i[selected]
        j_idx = peak_j[selected]
        used_threshold = float(peak_values[selected[-1]]) if keep_count else float(threshold)
        print(
            "Adaptive XPFC reconstruction: "
            f"local_maxima={len(peak_values)}, "
            f"above_threshold={int(np.sum(above_threshold))}, "
            f"target_atoms={target_count}, "
            f"selected_atoms={keep_count}, "
            f"effective_threshold={used_threshold:.6e}"
        )
    else:
        peaks = peak_mask & (phi_phys > threshold)
        if not peaks.any():
            raise ValueError("No peaks above reconstruction threshold")
        i_idx, j_idx = np.nonzero(peaks)
        print(
            "Fixed-threshold XPFC reconstruction: "
            f"local_maxima={len(peak_values)}, "
            f"above_threshold={len(i_idx)}, "
            f"threshold={threshold:.6e}"
        )

    # 3. **直接做线性映射**，而不是先用 model.dx 再 dimensionalize
    Nx, Ny = phi_phys.shape[1], phi_phys.shape[0]  # 注意 shape 是 (ny,nx)
    x_min, x_max = x_bounds
    y_min, y_max = y_bounds

    X_phys = x_min + j_idx * (x_max - x_min) / (Nx - 1)
    Y_phys = y_min + i_idx * (y_max - y_min) / (Ny - 1)
    z_phys = np.zeros_like(X_phys)

    # 4. SimBox 用这个物理边界
    xlo, xhi = x_min - margin, x_max + margin
    ylo, yhi = y_min - margin, y_max + margin
    zlo, zhi = float(-20), float(20)
    sim_box = SimBox((xlo, xhi), (ylo, yhi), (zlo, zhi))

    # 5. 构 atom_types 和 atoms
    if atom_type_masses is None:
        atom_type_masses = {int(atom_type): float(mass)}
    else:
        atom_type_masses = {
            int(type_id): float(type_mass)
            for type_id, type_mass in atom_type_masses.items()
        }
        if not atom_type_masses:
            raise ValueError("atom_type_masses must not be empty")

    atom_count = len(X_phys)
    if atom_type_assignments is None:
        if len(atom_type_masses) != 1:
            raise ValueError(
                "atom_type_assignments is required when multiple atom types are provided"
            )
        default_atom_type = next(iter(atom_type_masses))
        atom_type_assignments_array = np.full(atom_count, default_atom_type, dtype=int)
    else:
        atom_type_assignments_array = np.asarray(list(atom_type_assignments), dtype=int)
        if atom_type_assignments_array.shape != (atom_count,):
            raise ValueError(
                "atom_type_assignments length must match reconstructed atom count"
            )
        unknown_types = sorted(
            set(atom_type_assignments_array.tolist()) - set(atom_type_masses.keys())
        )
        if unknown_types:
            raise ValueError(
                f"atom_type_assignments contains undefined atom types: {unknown_types}"
            )

    atom_types = {
        type_id: AtomType(type_id, type_mass)
        for type_id, type_mass in atom_type_masses.items()
    }
    atoms = {
        idx: Atom(
            idx,
            int(atom_type_assignments_array[idx - 1]),
            (float(X_phys[idx - 1]), float(Y_phys[idx - 1]), float(z_phys[idx - 1])),
        )
        for idx in range(1, len(X_phys) + 1)
    }

    return LammpsData(sim_box, atom_types, atoms)


def save_physical_field_as_lammps_data(
    phi_phys: np.ndarray,
    model,  # GrapheneXPFCModel
    x_bounds: Tuple[float, float],
    y_bounds: Tuple[float, float],
    output_file: str,
    threshold: float,
    atom_type: int = 1,
    mass: float = 12.0,
    margin: float = 0,
    expected_atom_count: Optional[int] = None,
    adaptive_peak_selection: bool = True,
    atom_type_masses: Optional[Dict[int, float]] = None,
    atom_type_assignments: Optional[Sequence[int]] = None,
) -> None:
    data = physical_field_to_lammps_data(
        phi_phys,
        model,
        x_bounds,
        y_bounds,
        threshold,
        atom_type,
        mass,
        margin,
        expected_atom_count=expected_atom_count,
        adaptive_peak_selection=adaptive_peak_selection,
        atom_type_masses=atom_type_masses,
        atom_type_assignments=atom_type_assignments,
    )
    data.write(output_file)


def binary_physical_fields_to_lammps_data(
    total_phi_phys: np.ndarray,
    occupancy_field: np.ndarray,
    model,
    x_bounds: tuple[float, float],
    y_bounds: tuple[float, float],
    threshold: float,
    boron_atom_type: int = 1,
    nitrogen_atom_type: int = 2,
    atom_type_masses: Optional[Dict[int, float]] = None,
    margin: float = 0,
    expected_atom_count: Optional[int] = None,
    adaptive_peak_selection: bool = True,
) -> LammpsData:
    """
    Reconstruct typed atoms from a total density field plus a chemistry field.

    Peak positions are extracted from `total_phi_phys`, while atom type is
    assigned from the sign of `occupancy_field` at each detected peak:
      - occupancy >= 0 -> boron_atom_type
      - occupancy < 0  -> nitrogen_atom_type
    """
    if total_phi_phys.shape != occupancy_field.shape:
        raise ValueError("total_phi_phys and occupancy_field must have the same shape")

    neigh = maximum_filter(total_phi_phys, size=3, mode="wrap")
    peak_mask = total_phi_phys == neigh
    peak_i, peak_j = np.nonzero(peak_mask)
    if peak_i.size == 0:
        raise ValueError("No local maxima detected in reconstructed total density field")

    peak_values = total_phi_phys[peak_i, peak_j]
    above_threshold = peak_values > threshold

    if expected_atom_count is not None and adaptive_peak_selection:
        target_count = max(1, int(expected_atom_count))
        order = np.argsort(peak_values)[::-1]
        keep_count = min(target_count, len(order))
        selected = order[:keep_count]
        i_idx = peak_i[selected]
        j_idx = peak_j[selected]
    else:
        peaks = peak_mask & (total_phi_phys > threshold)
        if not peaks.any():
            raise ValueError("No peaks above reconstruction threshold")
        i_idx, j_idx = np.nonzero(peaks)

    atom_type_assignments = np.where(
        occupancy_field[i_idx, j_idx] >= 0.0,
        int(boron_atom_type),
        int(nitrogen_atom_type),
    )
    masses = atom_type_masses or {
        int(boron_atom_type): 10.81,
        int(nitrogen_atom_type): 14.007,
    }
    Nx, Ny = total_phi_phys.shape[1], total_phi_phys.shape[0]
    x_min, x_max = x_bounds
    y_min, y_max = y_bounds
    X_phys = x_min + j_idx * (x_max - x_min) / (Nx - 1)
    Y_phys = y_min + i_idx * (y_max - y_min) / (Ny - 1)
    z_phys = np.zeros_like(X_phys)

    xlo, xhi = x_min - margin, x_max + margin
    ylo, yhi = y_min - margin, y_max + margin
    zlo, zhi = float(-20), float(20)
    sim_box = SimBox((xlo, xhi), (ylo, yhi), (zlo, zhi))
    atom_types = {
        type_id: AtomType(type_id, type_mass)
        for type_id, type_mass in masses.items()
    }
    atoms = {
        idx: Atom(
            idx,
            int(atom_type_assignments[idx - 1]),
            (float(X_phys[idx - 1]), float(Y_phys[idx - 1]), float(z_phys[idx - 1])),
        )
        for idx in range(1, len(X_phys) + 1)
    }
    return LammpsData(sim_box, atom_types, atoms)


def save_binary_physical_fields_as_lammps_data(
    total_phi_phys: np.ndarray,
    occupancy_field: np.ndarray,
    model,
    x_bounds: tuple[float, float],
    y_bounds: tuple[float, float],
    output_file: str,
    threshold: float,
    boron_atom_type: int = 1,
    nitrogen_atom_type: int = 2,
    atom_type_masses: Optional[Dict[int, float]] = None,
    margin: float = 0,
    expected_atom_count: Optional[int] = None,
    adaptive_peak_selection: bool = True,
) -> None:
    data = binary_physical_fields_to_lammps_data(
        total_phi_phys=total_phi_phys,
        occupancy_field=occupancy_field,
        model=model,
        x_bounds=x_bounds,
        y_bounds=y_bounds,
        threshold=threshold,
        boron_atom_type=boron_atom_type,
        nitrogen_atom_type=nitrogen_atom_type,
        atom_type_masses=atom_type_masses,
        margin=margin,
        expected_atom_count=expected_atom_count,
        adaptive_peak_selection=adaptive_peak_selection,
    )
    data.write(output_file)


def ensure_dir(path: str):
    """确保目录存在"""
    if not os.path.exists(path):
        os.makedirs(path, exist_ok=True)


def load_batch_configs(config_path: str) -> List[Dict]:
    """加载批量配置文件，可为单个 dict 或 list[dict]"""
    with open(config_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, list):
        return data
    else:
        return [data]

# 辅助函数
def _load_configs_from_file(config_path: Path) -> List[dict]:
    """从 JSON 文件读取配置。

    文件内容既可以是单个 ``dict`` ，也可以是 ``list[dict]`` ，最终均返回 ``List``。
    """
    with config_path.open("r", encoding="utf-8") as f:
        data = json.load(f)

    if isinstance(data, dict):
        return [data]
    if isinstance(data, list):
        return data

    raise ValueError("配置文件格式错误：应为 dict 或 list[dict]。")

def run_shell(cmd: str) -> str:
    """运行 shell 命令并返回输出"""
    # input("Press any key to Continue?")
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    return result.stdout.strip()
