from multiscale_modules.workflow.DataReader import DataReader
import numpy as np
import matplotlib.pyplot as plt
from scipy.spatial import cKDTree
from matplotlib.collections import LineCollection
from matplotlib.patches import Circle

import json
# 使用并行版本以提高性能
try:
    from multiscale_modules.xpfc.GrapheneXPFCModel_Parallel import GrapheneXPFCModelParallel as GrapheneXPFCModel
    print("Using parallel XPFC model for better performance")
except ImportError:
    from multiscale_modules.xpfc.GrapheneXPFCModel import GrapheneXPFCModel
    print("Parallel XPFC not available, using original version")
from multiscale_modules.structure_generation.LargeScaleVoronoiGenerator import LargeScaleVoronoiGenerator
from multiscale_modules.xpfc.Nondimensionalizer import Nondimensionalizer
from multiscale_modules.structure_generation.VoronoiDensityField2D import VoronoiDensityField2D
from utils.utils import (
    evaluate_structure_changes,
    generate_bonds,
    save_physical_field_as_lammps_data,
    visualize_atoms_2d,
    write_scad,
    write_stl,
)
from utils.common import _shift_and_rescale_real


class GrapheneSimulation:
    """石墨烯模拟主类"""

    def __init__(
        self,
        structure_file: str,
        defect_file: str,
        output_dir: str = "./output",
        simulation_overrides: dict | None = None,
    ):
        """初始化模拟参数"""
        self.structure_file = structure_file
        self.defect_file = defect_file
        self.output_dir = output_dir
        self.reader = DataReader(structure_file, defect_file)

        self.GRID_PARAMS = {
            "nx_long_edge": 512,
            "boundary_method": "alpha_shape",
            "alpha_shape_scale": 0.72,
            "boundary_margin_factor": 1.0,
        }

        # 模拟参数
        self.XPFC_PARAMS = {
            "X": 2.5,
            "m": 3,  # MODIFIED: Was 6, changed to match old script
            "eta": 0.25,
            "chi": 0.5,  # MODIFIED: Was 0.1, changed to match old script
            "r0_a0_ratio": 1.22604,
            "peak_target": 0.98,
            "mean_target": 0.18,
            "constraint_weight": 0.01,
            "a0": 1.0,  # TODO: 动态计算 a0 (Still a TODO, but matches old script's a0_nd=1.0)
            "R": (
                4 * np.pi / np.sqrt(3) * 1.0
            ),  # TODO: 动态计算 R (Still a TODO, but matches old script's R_nd_val)
            # "vacuum_threshold_for_mask": 0.05, # Optionally add if you want it explicitly, otherwise default is fine
        }

        self.VORONOI_PARAMS = {
            "sigma_normal": 0.005,
            "sigma_defect": 0.002,
            "w_normal": 1.0,
            "w_defect": 2.5,
            "defect_radius": 0.012,
        }

        # 演化参数
        self.EVOLUTION_PARAMS = {
            "dt": 1e-7,  # MODIFIED: Was 1e-6
            "steps": 20000,
            "scheme": "semi-implicit",
            "mobility": 1.0,  # MODIFIED: Was 0.01
            "save_every": 200,  # MODIFIED: Was 100 (to match old script's save_every)
            "verbose": True,
            "activate_C3_step": 0,  # MODIFIED: Was 50 (though currently not functional in GrapheneXPFCModel.evolve)
        }

        # 保存密度场参数
        self.LAMMPS_PARAMS = {"atom_type": 1, "mass": 12.011, "margin": 10}
        self.PLOT_PARAMS = {"figsize": (40, 40)}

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

    def load_data(self):
        """加载并处理初始数据"""
        try:
            self.atoms = self.reader.read_structure_atoms()
            self.defects_centers = self.reader.read_defect_centers()
            self.rho_surf = self.reader.compute_atomic_surface_density(margin=0)
            self.x_bounds, self.y_bounds = self.reader.compute_bounds_from_structure(
                margin=0
            )

            print(f"原子面密度: {self.rho_surf:.4e} atoms/Å²")
            print(f"原子数: {len(self.atoms)}, 缺陷数: {len(self.defects_centers)}")
            print(f"原子坐标范围: x=[0,{self.x_bounds}], y=[0,{self.y_bounds}]")

            return True
        except Exception as e:
            print(f"数据加载失败: {str(e)}")
            return False

    def visualize_atoms(self):
        """可视化原子"""
        try:
            visualize_atoms_2d(
                self.atoms,
                **self.PLOT_PARAMS,
                save_path=f"{self.output_dir}/atoms_2d.png",
            )
            return True
        except Exception as e:
            print(f"原子可视化失败: {str(e)}")
            return False

    def nondimensionalize(self):
        """坐标无量纲化"""
        try:
            self.nd = Nondimensionalizer(self.x_bounds, self.y_bounds)
            self.atoms_nd = self.nd.nondimensionalize_coords(self.atoms)
            self.Lx_nd, self.Ly_nd = self.nd.Lx_nd, self.nd.Ly_nd
            print(f"原子坐标范围 (无量纲): x=[0,{self.Lx_nd}], y=[0,{self.Ly_nd}]")

            self.defects_nd = self.nd.nondimensionalize_2d(self.defects_centers)

            return True
        except Exception as e:
            print(f"无量纲化失败: {str(e)}")
            return False

    def setup_grid(self):
        """设置计算网格"""
        self.NX = int(self.GRID_PARAMS["nx_long_edge"])
        if self.Lx_nd >= self.Ly_nd:
            self.NY = int(round(self.NX * self.Ly_nd / self.Lx_nd))
        else:
            self.NY = int(round(self.NX * self.Lx_nd / self.Ly_nd))
        self.NY += self.NY % 2  # 保证偶数，FFT 更友好

        self.dx = (
            self.Lx_nd / (self.NX - 1)
            if self.Lx_nd >= self.Ly_nd
            else self.Ly_nd / (self.NY - 1)
        )
        self.sigma_rel = 1.5 * self.dx

        print(f"grid = {self.NX}×{self.NY},  dx = {self.dx:.4e}")
        return True

    def compute_voronoi_density(self):
        """计算Voronoi密度场"""
        try:
            vor_gen = LargeScaleVoronoiGenerator(self.atoms_nd, scale_factor=1)
            points_nd = np.asarray(self.atoms_nd)[:, :2]
            boundary_method = str(self.GRID_PARAMS.get("boundary_method", "alpha_shape"))
            if boundary_method == "rectangle":
                vor_gen.create_bounding_polygon(method="rectangle", alpha=0.0)
            elif boundary_method == "convex_hull":
                vor_gen.create_bounding_polygon(method="convex_hull", margin=0.0)
            elif points_nd.shape[0] >= 4:
                tree = cKDTree(points_nd)
                dists, _ = tree.query(points_nd, k=2)
                d_nn = float(np.median(dists[:, 1]))
                alpha = float(self.GRID_PARAMS.get("alpha_shape_scale", 0.72)) / max(d_nn, 1e-6)
                margin = float(self.GRID_PARAMS.get("boundary_margin_factor", 1.0)) * d_nn
                vor_gen.create_bounding_polygon(
                    method="alpha_shape",
                    alpha=alpha,
                    margin=margin,
                )
            else:
                vor_gen.create_bounding_polygon(method="convex_hull", margin=0.0)
            vor_gen.create_clipped_voronoi_with_bounding_polygon(finite_radius=100.0)            
            cell_polygons = vor_gen.export_cell_polygons(normalize=True)
            if not cell_polygons:
                raise RuntimeError("Voronoi polygons are empty after clipping.")

            polygon_indices = sorted(cell_polygons.keys())
            points_for_polygons = np.asarray(self.atoms_nd)[polygon_indices]
            ordered_polygons = {
                idx: cell_polygons[point_idx]
                for idx, point_idx in enumerate(polygon_indices)
            }
            vor_gen.visualize_clipped(
                figsize=(40, 30),
                save_path=f"{self.output_dir}/voronoi_clipped.png",
                line_width=9.0,
                defect_points=self.defects_nd,
                defect_linewidth=27.0,
            )
            
            self.voronoi_density = VoronoiDensityField2D(
                points_for_polygons,
                ordered_polygons,
                nx=self.NX,
                ny=self.NY,
                defect_centers=self.defects_nd,
                strict_gaussian_norm=True,
                x_bounds=(0, self.Lx_nd),
                y_bounds=(0, self.Ly_nd),
                **self.VORONOI_PARAMS,
            )

            self.voronoi_density.compute_density_field_fast()
            self.voronoi_density.visualize_density_field(
                save_path=f"{self.output_dir}/density_field.png"
            )

            return True
        except Exception as e:
            print(f"Voronoi密度场计算失败: {str(e)}")
            return False

    def setup_xpfc_model(self):
        """设置XPFC模型"""
        try:
            self.peak = self.voronoi_density.get_density_field().max()
            self.mean = self.voronoi_density.get_density_field().mean()
            self.avg_area = self.voronoi_density.avg_area

            n_init = _shift_and_rescale_real(
                self.voronoi_density.get_density_field(),
                mean_target=self.XPFC_PARAMS["mean_target"],
                peak_target=self.XPFC_PARAMS["peak_target"],
            )
            n_init = np.clip(n_init, 0, 1)  # 安全防护裁剪
            vacuum_noise_cutoff = 0.01
            n_init[n_init < vacuum_noise_cutoff] = 0.0
            self.n_init = n_init.copy()
            print(
                f"Cleaned n_init_for_model: "
                f"min={n_init.min():.3e}, "
                f"max={n_init.max():.3e}, "
                f"mean={n_init.mean():.3e}"
            )
            self.model = GrapheneXPFCModel(
                shape=(self.NY, self.NX),
                dx=self.dx,
                n_init=n_init,
                a0=self.XPFC_PARAMS["a0"],
                R=self.XPFC_PARAMS["R"],
                X=self.XPFC_PARAMS["X"],
                m=self.XPFC_PARAMS["m"],
                eta=self.XPFC_PARAMS["eta"],
                chi=self.XPFC_PARAMS["chi"],
                r0_a0_ratio=self.XPFC_PARAMS["r0_a0_ratio"],
                # 将 constraint_weight 映射到 morphological_constraint_weight
                morphological_constraint_weight=self.XPFC_PARAMS.get(
                    "constraint_weight", 0.1
                ),
                # 如果 XPFC_PARAMS 中没有给出 vacuum_threshold_for_mask，就用默认 0.05
                vacuum_threshold_for_mask=self.XPFC_PARAMS.get(
                    "vacuum_threshold_for_mask", 0.05
                ),
                x_bounds=(0, self.Lx_nd),
                y_bounds=(0, self.Ly_nd),
            )
            return True
        except Exception as e:
            print(f"XPFC模型设置失败: {str(e)}")
            return False

    def evolve(self):
        """执行XPFC演化，保存初始状态并打印初始自由能，时间演化（小步长）"""
        try:
            self.initial_field = self.model.n.copy()  # 使用 n 而不是 density_field
            print(f"Initial free energy: {self.model.free_energy():.6e}")

            self.model.evolve(**self.EVOLUTION_PARAMS)

            # TODO：异步获取演化参数（self.model 经过迭代后已经修改）
            self.evolved_field = self.model.n.copy()
            return True
        except Exception as e:
            print(f"XPFC演化失败: {str(e)}")
            return False

    def evaluate_and_visualize(self):
        """评估和可视化结果"""
        try:
            # 评估结构变化
            evaluate_structure_changes(
                self.initial_field,
                self.evolved_field,
                title="XPFC Structure Evolution Analysis",
                save_path=f"{self.output_dir}/structure_changes.png",
            )

            # 可视化
            self.model.plot_energy_evolution(
                save_path=f"{self.output_dir}/energy_evolution.png"
            )
            vmin, vmax = np.percentile(self.model.n, [5, 99.5])
            overlay_radius = None
            if self.defects_nd:
                coords = np.asarray(self.atoms_nd)[:, :2]
                if coords.shape[0] >= 2:
                    tree = cKDTree(coords)
                    dists, _ = tree.query(coords, k=2)
                    d_nn = float(np.median(dists[:, 1]))
                    overlay_radius = 2.0 * d_nn
            self.model.visualize(
                "Evolved from MD seed",
                save_path=f"{self.output_dir}/xpfc_evolution.png",
                figsize=(12, 12),
                dpi=200,
                interpolation="nearest",
                vmin=vmin,
                vmax=vmax,
                overlay_points=self.defects_nd,
                overlay_radius=overlay_radius,
            )
            self._plot_xpfc_with_bonds(
                save_path=f"{self.output_dir}/xpfc_evolution_with_bonds.png",
                defect_points=self.defects_nd,
                defect_radius=overlay_radius,
            )
            self.model.save_gif(f"{self.output_dir}/xpfc_evolution.gif")

            # 物理单位的密度场可视化
            self.phi_phys = self.nd.dimensionalize_field(self.model.n, self.rho_surf)
            self._plot_density_field(self.phi_phys)
            return True
        except Exception as e:
            print(f"评估和可视化失败: {str(e)}")
            return False

    def save_density_field(self):
        try:
            output_file = f"{self.output_dir}/orginal_reconstructed_from_xpfc.data"
            save_physical_field_as_lammps_data(
                phi_phys=self.phi_phys,
                model=self.model,
                x_bounds=self.x_bounds,
                y_bounds=self.y_bounds,
                output_file=output_file,
                threshold=self.phi_phys.mean()
                + 0.1 * (self.phi_phys.max() - self.phi_phys.min()),
                expected_atom_count=len(self.atoms),
                adaptive_peak_selection=True,
                **self.LAMMPS_PARAMS,
            )
            print(f"物理密度场已保存到: {output_file}")
            return True
        except Exception as e:
            print(f"物理密度场保存失败: {str(e)}")
            return False

    def density_to_stl(self):
        """将密度场转换为STL文件(调试使用)"""
        orginal_coords = np.asarray(self.atoms_nd)[:, :2]
        orginal_scale = 100  # 如果需要放大
        orginal_coords = orginal_coords * orginal_scale
        orginal_coords_3d = np.hstack(
            [orginal_coords, np.zeros((orginal_coords.shape[0], 1))]
        )

        # 1. 自动计算最近邻距离
        orginal_tree = cKDTree(orginal_coords_3d)
        orginal_dists, _ = orginal_tree.query(
            orginal_coords_3d, k=2
        )  # k=2: 自己和最近邻
        orginal_d_nn = np.median(orginal_dists[:, 1])  # 排除自己

        # 2. 自适应设置参数
        orginal_atom_radius = orginal_d_nn * 0.35
        orginal_bond_radius = orginal_d_nn * 0.18
        orginal_bond_cutoff = orginal_d_nn * 1.1

        # 3. 生成bond和SCAD
        orginal_bonds = generate_bonds(orginal_coords_3d, cutoff=orginal_bond_cutoff)
        write_scad(
            orginal_coords_3d,
            orginal_bonds,
            orginal_atom_radius,
            orginal_bond_radius,
            filename=f"{self.output_dir}/orginal_graphene_from_density.scad",
        )
        print(
            f"自动匹配参数: d_nn={orginal_d_nn:.3f}, atom_radius={orginal_atom_radius:.3f}, bond_radius={orginal_bond_radius:.3f}, bond_cutoff={orginal_bond_cutoff:.3f}"
        )
        write_stl(
            orginal_coords_3d,
            orginal_bonds,
            orginal_atom_radius,
            orginal_bond_radius,
            f"{self.output_dir}/orginal_graphene_from_density.stl",
            fn=48,
        )

    def _plot_density_field(self, phi_phys):
        """绘制密度场"""
        fig = plt.figure(**self.PLOT_PARAMS)
        fig.patch.set_facecolor('white')
        ax = plt.gca()
        ax.set_facecolor('white')
        extent = [0, self.model.nx * self.model.dx, 0, self.model.ny * self.model.dx]
        # Use 'gray' colormap instead of 'binary_r' for white background
        plt.imshow(phi_phys, origin="lower", cmap="gray", extent=extent)
        plt.xlabel("X (physical units)")
        plt.ylabel("Y (physical units)")
        plt.title("Physical Density Field")
        plt.colorbar(label="density (physical)")
        plt.tight_layout()
        plt.savefig(f"{self.output_dir}/density_physical.png", dpi=300, facecolor='white', bbox_inches='tight')

    def _plot_xpfc_with_bonds(
        self,
        save_path: str,
        defect_points=None,
        defect_radius: float | None = None,
    ) -> None:
        coords = np.asarray(self.atoms_nd)
        if coords.size == 0:
            return
        coords_2d = coords[:, :2]
        coords_3d = np.column_stack([coords_2d, np.zeros(coords_2d.shape[0])])

        bond_cutoff_phys = 1.6 * 1.421
        bond_cutoff_nd = bond_cutoff_phys * self.nd.scale
        bonds = generate_bonds(coords_3d, cutoff=bond_cutoff_nd)
        lines = [[coords_2d[i], coords_2d[j]] for i, j in bonds]

        vmin, vmax = np.percentile(self.model.n, [5, 99.5])
        fig, ax = plt.subplots(figsize=(12, 12), dpi=200)
        fig.patch.set_facecolor("white")
        ax.set_facecolor("white")
        extent = [self.model.x_min, self.model.x_max, self.model.y_min, self.model.y_max]
        im = ax.imshow(
            self.model.n,
            cmap="gray",
            origin="lower",
            extent=extent,
            interpolation="nearest",
            vmin=vmin,
            vmax=vmax,
        )
        if lines:
            lc = LineCollection(lines, colors="#00bcd4", linewidths=0.4, alpha=0.7)
            ax.add_collection(lc)
        ax.scatter(
            coords_2d[:, 0],
            coords_2d[:, 1],
            s=4,
            c="#ffcc00",
            alpha=0.8,
            linewidths=0,
        )
        if defect_points is not None:
            defect_points = np.asarray(defect_points)
            if defect_points.ndim == 1:
                defect_points = defect_points.reshape(1, -1)
            if defect_points.size:
                defect_points = defect_points[:, :2]
                radius = defect_radius if defect_radius is not None else 2.0 * self.dx
                for x, y in defect_points:
                    ax.add_patch(
                        Circle(
                            (float(x), float(y)),
                            radius=radius,
                            fill=False,
                            edgecolor="red",
                            linewidth=2.0,
                            alpha=0.9,
                        )
                    )
                ax.scatter(
                    defect_points[:, 0],
                    defect_points[:, 1],
                    s=20,
                    c="red",
                    alpha=0.9,
                )
        ax.set_aspect("equal")
        ax.set_xlabel("X (dimensionless)")
        ax.set_ylabel("Y (dimensionless)")
        ax.set_title("XPFC Density with Bonds (MD seed)")
        fig.colorbar(im, ax=ax, label="n (density)")
        fig.tight_layout()
        fig.savefig(save_path, facecolor="white")
        plt.close(fig)

    def export_variables(self):
        """导出所有重要变量到JSON文件"""
        try:
            # 收集所有重要变量
            variables = {
                # 基本参数
                "basic_params": {
                    "structure_file": self.structure_file,
                    "defect_file": self.defect_file,
                    "rho_surf": float(self.rho_surf),
                    "x_bounds": [float(x) for x in self.x_bounds],
                    "y_bounds": [float(y) for y in self.y_bounds],
                },
                # 无量纲化参数
                "nondimensional_params": {
                    "Lx_nd": float(self.Lx_nd),
                    "Ly_nd": float(self.Ly_nd),
                    "atoms_count": len(self.atoms_nd),
                    "defects_count": len(self.defects_nd),
                },
                # 网格参数
                "grid_params": {
                    "NX": self.NX,
                    "NY": self.NY,
                    "dx": float(self.dx),
                    "sigma_rel": float(self.sigma_rel),
                },
                # Voronoi密度场参数
                "voronoi_params": {
                    "peak": float(self.peak),
                    "mean": float(self.mean),
                    "avg_area": float(self.avg_area),
                },
                # XPFC模型参数
                "xpfc_params": self.XPFC_PARAMS,
                # 演化参数
                "evolution_params": self.EVOLUTION_PARAMS,
                # 演化结果
                "evolution_results": {
                    "initial_free_energy": float(self.model.free_energy()),
                    "final_free_energy": float(self.model.free_energy()),
                    "evolution_steps": self.EVOLUTION_PARAMS["steps"],
                },
            }

            # 保存到JSON文件
            output_file = f"{self.output_dir}/simulation_variables.json"
            with open(output_file, "w", encoding="utf-8") as f:
                json.dump(variables, f, indent=4, ensure_ascii=False)

            print(f"变量已导出到: {output_file}")
            return True

        except Exception as e:
            print(f"变量导出失败: {str(e)}")
            return False

    def run(self):
        """运行完整模拟流程"""
        steps = [
            (self.load_data, "加载数据"),
            (self.nondimensionalize, "无量纲化"),
            (self.visualize_atoms, "可视化原子"),
            (self.setup_grid, "设置网格"),
            (self.compute_voronoi_density, "计算Voronoi密度场"),
            (self.setup_xpfc_model, "设置XPFC模型"),
            (self.evolve, "执行XPFC演化"),
            (self.evaluate_and_visualize, "评估和可视化"),
            (self.save_density_field, "保存密度场"),
        ]

        for step_func, step_name in steps:
            print(f"\n执行步骤: {step_name}")
            if not step_func():
                print(f"步骤 '{step_name}' 失败")
                return False
        return True
