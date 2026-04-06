import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import fftconvolve


class VoronoiDensityField2D:
    """
    用闭合 Voronoi 多边形直接叠加高斯，避免重复计算几何。
    必须传入：
        • points         – (N,2) array, 与 polygons 顺序一致
        • cell_polygons  – {idx: shapely Polygon}
    """

    def __init__(
        self,
        points,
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
        x_bounds,
        y_bounds
    ):
        self.points = np.asarray(points)
        if self.points.shape[1] > 2:
            self.points = self.points[:, :2]

        self.polygons = cell_polygons
        self.cell_areas = np.array([poly.area for poly in cell_polygons.values()])
        self.avg_area = self.cell_areas.mean()
        # 无量纲化边界
        self.x_min, self.x_max = x_bounds
        self.y_min, self.y_max = y_bounds

        # 网格
        self.nx, self.ny = int(nx), int(ny)
        self.x = np.linspace(self.x_min, self.x_max, self.nx)
        self.y = np.linspace(self.y_min, self.y_max, self.ny)
        self.X, self.Y = np.meshgrid(self.x, self.y, indexing="xy")
        self.grid_step_x = (self.x_max - self.x_min) / (self.nx - 1)
        self.grid_step_y = (self.y_max - self.y_min) / (self.ny - 1)
        # 高斯参数
        self.sigma_n, self.sigma_d = sigma_normal, sigma_defect
        self.w_n, self.w_d = w_normal, w_defect
        self.defect_centers = defect_centers or []
        self.defect_radius = defect_radius
        self.strict_gaussian_norm = strict_gaussian_norm

        self.density_field = np.zeros((self.ny, self.nx), dtype=np.float32)
        self._computed = False

    # ---------- 缺陷判断 ----------
    def _chi(self, x, y):
        for dc in self.defect_centers:
            if np.hypot(x - dc[0], y - dc[1]) < self.defect_radius:
                return 1.0
        return 0.0

    # ---------- 修正版FFT快速密度场计算 ----------
    def compute_density_field_fast(self):
        """
        理论一致的FFT快速算法：
        • 保持与compute_density_field()相同的物理模型
        • 使用多尺度FFT处理不同高斯宽度
        • 正确处理边界条件和质量守恒
        • 统一物理量纲：[原子数/面积]
        """
        # ------------------------------------------------------------------
        # 1. 计算每个原子的自适应参数（与正常版本一致）
        # ------------------------------------------------------------------
        atom_sigmas = np.zeros(len(self.points))
        atom_weights = np.zeros(len(self.points))
        
        for idx, center in enumerate(self.points):
            chi = self._chi(*center)
            # 与compute_density_field()完全一致的参数计算
            sigma = self.sigma_n + chi * (self.sigma_d - self.sigma_n)
            sigma *= np.sqrt(self.cell_areas[idx] / self.avg_area)
            w = self.w_n + chi * (self.w_d - self.w_n)
            
            atom_sigmas[idx] = sigma
            atom_weights[idx] = w
        
        # ------------------------------------------------------------------
        # 2. 多尺度FFT：按高斯宽度分组处理
        # ------------------------------------------------------------------
        # 将相似的sigma值分组（减少FFT计算次数）
        unique_sigmas, group_indices = np.unique(
            np.round(atom_sigmas / (self.grid_step_x * 0.001)), return_inverse=True
        )
        unique_sigmas = unique_sigmas * (self.grid_step_x * 0.001)  # 恢复实际值
        
        density_field = np.zeros((self.ny, self.nx), dtype=np.float64)
        
        for group_id, sigma_group in enumerate(unique_sigmas):
            group_mask = (group_indices == group_id)
            if not np.any(group_mask):
                continue
                
            group_points = self.points[group_mask]
            group_weights = atom_weights[group_mask]
            
            # CIC分布（修正边界处理）
            rho_group = np.zeros((self.ny, self.nx), dtype=np.float64)
            rho_group = self._distribute_cic_with_boundary_check(
                rho_group, group_points, group_weights
            )
            
            # 构造对应的高斯核
            gk = self._create_gaussian_kernel(sigma_group)
            
            # FFT卷积
            convolved = fftconvolve(rho_group, gk, mode="same")
            density_field += convolved
        
        # ------------------------------------------------------------------
        # 3. 物理正确的归一化
        # ------------------------------------------------------------------
        density_field = self._normalize_density_field(density_field)
        
        self.density_field = density_field.astype(np.float32)
        self._computed = True

    def _distribute_cic_with_boundary_check(self, rho, points, weights):
        """正确处理边界的CIC分布，保持质量守恒"""
        fx = (points[:, 0] - self.x_min) / self.grid_step_x
        fy = (points[:, 1] - self.y_min) / self.grid_step_y
        
        # 过滤边界外的原子
        valid_mask = ((fx >= 0) & (fx <= self.nx-1) & 
                      (fy >= 0) & (fy <= self.ny-1))
        
        if not np.any(valid_mask):
            return rho
            
        fx, fy = fx[valid_mask], fy[valid_mask]
        weights = weights[valid_mask]
        
        ix0, iy0 = np.floor(fx).astype(int), np.floor(fy).astype(int)
        wx, wy = fx - ix0, fy - iy0
        
        # 边界检查：只处理完全在域内的原子
        boundary_mask = ((ix0 >= 0) & (ix0 < self.nx-1) & 
                         (iy0 >= 0) & (iy0 < self.ny-1))
        
        if np.any(boundary_mask):
            # 内部原子：正常CIC分布
            ix0_in, iy0_in = ix0[boundary_mask], iy0[boundary_mask]
            wx_in, wy_in = wx[boundary_mask], wy[boundary_mask]
            weights_in = weights[boundary_mask]
            
            np.add.at(rho, (iy0_in, ix0_in), weights_in * (1-wx_in) * (1-wy_in))
            np.add.at(rho, (iy0_in, ix0_in+1), weights_in * wx_in * (1-wy_in))
            np.add.at(rho, (iy0_in+1, ix0_in), weights_in * (1-wx_in) * wy_in)
            np.add.at(rho, (iy0_in+1, ix0_in+1), weights_in * wx_in * wy_in)
        
        # 边界原子：使用最近邻分配（保持质量守恒）
        edge_mask = ~boundary_mask
        if np.any(edge_mask):
            ix_edge = np.clip(np.round(fx[edge_mask]).astype(int), 0, self.nx-1)
            iy_edge = np.clip(np.round(fy[edge_mask]).astype(int), 0, self.ny-1)
            weights_edge = weights[edge_mask]
            np.add.at(rho, (iy_edge, ix_edge), weights_edge)
        
        return rho

    def _create_gaussian_kernel(self, sigma):
        """创建归一化的高斯卷积核"""
        # 转换为像素单位
        sigma_px_x = sigma / self.grid_step_x
        sigma_px_y = sigma / self.grid_step_y
        
        # 创建频域中心化的网格
        x = np.arange(self.nx) - self.nx // 2
        y = np.arange(self.ny) - self.ny // 2
        Xk, Yk = np.meshgrid(x, y, indexing="xy")
        
        # 高斯核
        gk = np.exp(-(Xk**2 / (2 * sigma_px_x**2) + Yk**2 / (2 * sigma_px_y**2)))
        
        # 严格归一化：确保积分为1
        gk /= gk.sum()  # 离散归一化
        
        return gk

    def _normalize_density_field(self, density_field):
        """物理正确的归一化：确保总积分等于原子数"""
        grid_area = self.grid_step_x * self.grid_step_y
        current_total = density_field.sum() * grid_area
        
        # 归一化到原子总数
        if current_total > 0:
            density_field *= len(self.points) / current_total
        
        return density_field

    # ---------- 显式逐点版（较慢，但演示完整公式） ----------
    def compute_density_field(self):
        n = np.zeros_like(self.density_field, dtype=np.float64)
        flatX, flatY = self.X.ravel(), self.Y.ravel()

        for idx, center in enumerate(self.points):
            chi = self._chi(*center)
            sigma = self.sigma_n + chi * (self.sigma_d - self.sigma_n)
            sigma *= np.sqrt(self.cell_areas[idx] / self.avg_area)
            w = self.w_n + chi * (self.w_d - self.w_n)

            dist2 = (flatX - center[0]) ** 2 + (flatY - center[1]) ** 2
            g = np.exp(-dist2 / (2 * sigma**2)) * w
            if self.strict_gaussian_norm:
                g /= 2 * np.pi * sigma**2
            n += g.reshape(self.ny, self.nx)

        grid_area = self.grid_step_x * self.grid_step_y
        current_total = n.sum() * grid_area
        if current_total > 0:
            n *= len(self.points) / current_total
        self.density_field = n.astype(np.float32)
        self._computed = True

    # ---------- 可视化 ----------
    def visualize_density_field(self, figsize=(40, 30), save_path=None):
        if not self._computed:
            raise RuntimeError("请先计算密度场：compute_density_field()")

        fig, ax = plt.subplots(figsize=figsize)
        fig.patch.set_facecolor('white')
        ax.set_facecolor('white')

        # 注意！这里是根据 self.x 和 self.y 的真实范围决定 extent
        extent = [self.x.min(), self.x.max(), self.y.min(), self.y.max()]
        im = ax.imshow(
            self.density_field.T,  # 注意是 transpose
            origin="lower",
            extent=extent,  # ★ 使用真实边界
            cmap="binary_r",
            interpolation="nearest",
        )
        ax.set_aspect("equal", adjustable="box")
        ax.set_xlabel("X (dimensionless)")
        ax.set_ylabel("Y (dimensionless)")
        plt.colorbar(im, ax=ax, label="density")
        plt.title("Voronoi density field")

        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches="tight", facecolor='white')
        else:
            plt.show()

    # ---------- 辅助 ----------
    def get_density_field(self):
        return self.density_field
