import numpy as np


# ============================================================
# 2. 无量纲化类
# ============================================================
class Nondimensionalizer:
    """
    无量纲化和逆无量纲化工具：
      • 按最大边长统一缩放以保持 x/y 比例
      • 支持 3D 坐标和 2D 坐标的无量纲化
      • 支持密度场和网格坐标的逆无量纲化
    """

    def __init__(self, x_bounds: tuple[float, float], y_bounds: tuple[float, float]):
        self.x_min, self.x_max = x_bounds
        self.y_min, self.y_max = y_bounds
        self.Lx = self.x_max - self.x_min
        self.Ly = self.y_max - self.y_min
        # 统一缩放系数，保持 x/y 比例
        self.Lmax = max(self.Lx, self.Ly)
        self.scale = 1.0 / self.Lmax
        # 无量纲后边界
        self.Lx_nd = self.Lx * self.scale
        self.Ly_nd = self.Ly * self.scale

    def nondimensionalize_coords(
        self, coords: list[tuple[float, float, float]]
    ) -> list[tuple[float, float, float]]:
        """
        将 3D 坐标 (x,y,z) → (x',y',z)；保持 z 不变
        """
        result = []
        for x, y, z in coords:
            x_nd = (x - self.x_min) * self.scale
            y_nd = (y - self.y_min) * self.scale
            result.append((x_nd, y_nd, z))
        return result

    def nondimensionalize_2d(
        self, coords: list[tuple[float, float]]
    ) -> list[tuple[float, float]]:
        """
        将 2D 坐标 (x,y) → (x',y')
        """
        result = []
        for x, y in coords:
            x_nd = (x - self.x_min) * self.scale
            y_nd = (y - self.y_min) * self.scale
            result.append((x_nd, y_nd))
        return result

    def dimensionalize_field(self, phi_nd: np.ndarray, rho_ref: float) -> np.ndarray:
        """
        将无量纲密度场 φ_nd 还原为物理密度场 φ = φ_nd * ρ_ref + ρ_ref
        """
        return phi_nd * rho_ref + rho_ref

    def dimensionalize_grid(
        self, X_nd: np.ndarray, Y_nd: np.ndarray
    ) -> tuple[np.ndarray, np.ndarray]:
        """
        将无量纲网格 (X_nd, Y_nd) 逆变换到物理坐标 (X, Y)
        """
        X = X_nd * self.Lmax + self.x_min
        Y = Y_nd * self.Lmax + self.y_min
        return X, Y

    def dimensionalize_field_with_coords(
        self, phi_nd: np.ndarray, rho_ref: float, X_nd: np.ndarray, Y_nd: np.ndarray
    ) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """
        同时处理密度场和网格坐标的逆无量纲化
        返回 (phi, X, Y)
        """
        phi = self.dimensionalize_field(phi_nd, rho_ref)
        X, Y = self.dimensionalize_grid(X_nd, Y_nd)
        return phi, X, Y
