from typing import List, Optional, Tuple
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
from scipy.fft import fft2, ifft2
from scipy import special
import imageio
from scipy.signal import correlate2d

import sys
import os
utils_path = os.path.join(os.path.dirname(__file__), '../../utils')
sys.path.append(utils_path)
from common import _shift_and_rescale_real


class GrapheneXPFCModel:
    def __init__(
        self,
        shape: tuple[int, int],
        dx: float,
        n_init: Optional[np.ndarray],
        a0: float,
        R: float,  # 确保这些PFC参数都被正确地赋值给 self.R 等属性
        X: float,
        m: int,
        eta: float,
        chi: float,
        r0_a0_ratio: float,
        morphological_constraint_weight: float = 0.0,
        vacuum_threshold_for_mask: float = 0.05,  # <--- 新增或确保此参数存在于定义中
        x_bounds: tuple[float, float] = (0.0, 1.0),
        y_bounds: tuple[float, float] = (0.0, 1.0),
        # 您可以移除不再使用的 peak_target, mean_target, 以及旧的 constraint_weight
    ) -> None:
        self.ny, self.nx = shape
        self.shape = shape
        self.dx = dx

        # 确保所有PFC物理参数都被存储为实例属性
        self.a0 = a0
        self.R = R
        self.X = X
        self.m = m
        self.eta = eta
        self.chi = chi
        self.r0_a0_ratio = r0_a0_ratio
        self.r0 = self.r0_a0_ratio * self.a0

        self.x_min, self.x_max = x_bounds  # 无量纲化后的x边界
        self.y_min, self.y_max = y_bounds  # 无量纲化后的y边界

        self.n = np.zeros(self.shape, dtype=np.float64)
        if n_init is not None:
            if n_init.shape != self.shape:
                raise ValueError(
                    f"n_init shape {n_init.shape} mismatch with grid shape {self.shape}"
                )
            self.n[:] = n_init

        self.n0 = self.n.copy()  # n0 是形态约束的目标场

        self.morph_constraint_weight = morphological_constraint_weight
        self.vacuum_threshold_for_mask = (
            vacuum_threshold_for_mask  # <--- 存储传入的阈值
        )

        if self.morph_constraint_weight > 0:
            # 根据 n0 和 vacuum_threshold_for_mask 创建约束掩码
            self.constraint_mask = (self.n0 >= self.vacuum_threshold_for_mask).astype(
                float
            )
            print(
                f"Morphological constraint mask generated. Non-zero elements: {np.sum(self.constraint_mask > 0)}/{self.constraint_mask.size} using threshold {self.vacuum_threshold_for_mask}"
            )
        else:
            self.constraint_mask = np.ones_like(self.n0)

        self.frames: List[np.ndarray] = []  # type: ignore
        self.energy_curve: List[float] = []

        kx = np.fft.fftfreq(self.nx, d=self.dx) * 2 * np.pi
        ky = np.fft.fftfreq(self.ny, d=self.dx) * 2 * np.pi
        self.KX, self.KY = np.meshgrid(kx, ky)
        self.K2 = self.KX**2 + self.KY**2
        self._C2k = self._build_C2_hat()  # 依赖 self.R, self.r0 等
        self._C3 = self._build_C3_kernels()  # 依赖 self.X, self.m, self.r0 等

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

    # ------------------------------------------------------------------
    # kernels
    # ------------------------------------------------------------------
    def _build_C2_hat(self) -> np.ndarray:
        k = np.sqrt(self.K2)
        C2 = np.zeros_like(k)
        nz = k > 0
        C2[nz] = -2 * self.R * special.j1(self.r0 * k[nz]) / (self.r0 * k[nz])
        C2[~nz] = -self.R
        return C2

    def _build_C3_kernels(self) -> List[np.ndarray]:
        k = np.sqrt(self.K2)  # 波数幅值
        th = np.arctan2(self.KY, self.KX)  # 极角 θ
        # m 阶 Bessel 函数 Jm(r0 * k)
        Jm = np.where(k > 0, special.jv(self.m, self.r0 * k), 0.0)
        # 振幅因子 X，和 (i^m) 相位
        base = self.X * (1j**self.m) * Jm
        # 分解出两个正交分量
        C3a = base * np.cos(self.m * th)
        C3b = base * np.sin(self.m * th)
        return [C3a, C3b]

    # ------------------------------------------------------------------
    # thermodynamic quantities
    # ------------------------------------------------------------------
    def free_energy(self, n: Optional[np.ndarray] = None) -> float:
        if n is None:
            n = self.n

        Fid = (
            np.sum(0.5 * n**2 - self.eta * n**3 / 6 + self.chi * n**4 / 12) * self.dx**2
        )  # 检查您eta,chi的定义，可能n^3前是eta/3, n^4前是chi/4
        nh = fft2(n)
        F2 = -0.5 * np.sum(n * ifft2(self._C2k * nh).real) * self.dx**2
        F3 = 0.0
        if (
            self.X != 0 and self._C3
        ):  # Only add F3 if X is non-zero (often controls C3 strength)
            for k3_kernel in self._C3:
                s = ifft2(k3_kernel * nh).real
                F3 += -np.sum(n * s**2) * self.dx**2 / 3.0  # 再次确认此项的系数和形式

        F_pfc = Fid + F2 + F3

        F_constraint = 0.0
        if self.morph_constraint_weight > 0:
            F_constraint = (
                0.5
                * self.morph_constraint_weight
                * np.sum(self.constraint_mask * (n - self.n0) ** 2)  # 应用掩码
                * self.dx**2
            )

        return F_pfc + F_constraint

    def chemical_potential(self, n: Optional[np.ndarray] = None) -> np.ndarray:
        if n is None:
            n = self.n

        mu_id = (
            n - 0.5 * self.eta * n**2 + (self.chi / 3.0) * n**3
        )  # 对应 F_id 中的系数
        mu_2_contrib = ifft2(self._C2k * fft2(n)).real  # This is - mu_from_F2
        # F2 = -0.5 * sum(n * mu_2_contrib), so dF2/dn = -mu_2_contrib

        mu_3_contrib = np.zeros_like(n)
        if self.X != 0 and self._C3:
            nh = fft2(n)
            for k3_kernel in self._C3:
                s_val = ifft2(k3_kernel * nh).real
                # Functional derivative of F3 = -sum(n * s^2)/3 w.r.t n is complex.
                # Your original: (s_val**2 + ifft2(np.conj(k3_kernel) * fft2(2 * n * s_val)).real) / 3.0
                # This needs careful derivation. For a simple s independent of n, it would be -s^2/3.
                # But s depends on n.
                # Let's use your original formulation for mu_3:
                mu_3_contrib += (
                    s_val**2 + ifft2(np.conj(k3_kernel) * fft2(2 * n * s_val)).real
                ) / 3.0

        mu_pfc = (
            mu_id - mu_2_contrib + mu_3_contrib
        )  # Note: - mu_2_contrib because of how F2 was defined.

        mu_constraint = 0.0
        if self.morph_constraint_weight > 0:
            mu_constraint = (
                self.morph_constraint_weight * self.constraint_mask * (n - self.n0)
            )

        return mu_pfc + mu_constraint

    # ------------------------------------------------------------------
    # evolution
    # ------------------------------------------------------------------
    # In GrapheneXPFCModel class:
    def evolve(
        self,
        dt: float,
        steps: int,
        scheme: str = "semi-implicit",
        mobility: float = 1.0,
        save_every: int = 100,
        corr_every: int = 200,
        verbose: bool = True,
        noise_level: float = 0.000,  # 通常设为0，因为 n_init 已经很好
        activate_C3_step: int = 0,
    ) -> np.ndarray:

        k2_for_op = (
            self.K2
        )  # K^2 operator for d/dt = M * K^2 * mu type equations if mu is chem pot.
        # Or -K^2 if d/dt = M * nabla^2 mu = M * (-K^2) mu_fourier
        # Your previous explicit scheme used -M*dt*K2*fft2(mu). We'll stick to that.

        # Linear operator part for semi-implicit scheme from F2 term
        # F2 = -0.5 * sum(n * ifft2(C2k*nh)) --> mu2_contribution_to_total_mu = -ifft2(C2k*nh)
        # The term treated implicitly is -C2k (in Fourier space)
        linear_op_fourier_implicit = (
            -self._C2k
        )  # This is the linear operator H such that mu_lin = H*n

        self.energy_curve = []
        if (
            not self.frames and save_every > 0
        ):  # Add initial frame only if starting new frame list
            self.frames.append(self.n.copy())
            self.energy_curve.append(self.free_energy())

        if noise_level > 0 and steps > 0:
            # ... (add noise as before if needed, but n_init from MD usually doesn't need it) ...
            pass

        for s in range(1, steps + 1):
            mu_total = self.chemical_potential(
                self.n
            )  # This now includes morphological constraint
            nh = fft2(self.n)

            if scheme.lower() in {"semi-implicit", "imex"}:
                # mu_total = mu_linear_implicit_PFC + mu_nonlinear_explicit_all_other
                # mu_linear_implicit_PFC_fourier = linear_op_fourier_implicit * nh
                mu_explicit_fourier = fft2(
                    mu_total - ifft2(linear_op_fourier_implicit * nh).real
                )

                # Denominator: 1 - M * dt * (-K^2) * (linear_op_fourier_implicit)
                # (Using the d/dt = M*nabla^2(mu) convention, so nabla^2 -> -K^2)
                denom = 1.0 - mobility * dt * (-self.K2) * linear_op_fourier_implicit
                denom[denom == 0] = (
                    1e-16  # Avoid division by zero if any denom element is zero
                )

                nh_new = (nh + mobility * dt * (-self.K2) * mu_explicit_fourier) / denom

            elif scheme.lower() == "explicit":
                mu_h = fft2(mu_total)
                nh_new = nh - mobility * dt * (
                    self.K2 * mu_h
                )  # d/dt = M * nabla^2 mu = -M * K^2 mu_h
            else:
                raise ValueError(f"Unknown scheme: {scheme}")

            self.n = ifft2(nh_new).real

            # --- 旧的统计型约束已移除 ---

            if not self.check_density_health(verbose=False):
                print(
                    f"\n[Warning] Unhealthy density field at step {s}, aborting evolution."
                )
                break

            if save_every > 0 and s % save_every == 0:
                self.frames.append(self.n.copy())
                self.energy_curve.append(self.free_energy())

            if verbose and (s % 200 == 0 or s == steps):
                print(
                    f"{scheme:<12s} step {s:6d}/{steps}  F={self.free_energy():.3e}",
                    end="\r",
                )

        if verbose:
            print()
        if save_every > 0 and (
            steps % save_every != 0 or not self.energy_curve or s < steps
        ):  # Ensure last step is recorded
            if not self.frames or not np.array_equal(
                self.frames[-1], self.n
            ):  # Avoid duplicate if already saved
                self.frames.append(self.n.copy())
                self.energy_curve.append(self.free_energy())
        return self.n

    def check_density_health(self, verbose: bool = False) -> bool:
        """
        检查当前密度场是否正常。
        - 没有NaN
        - 没有Inf
        - 没有数值爆炸 (abs(n) 不超过10)
        """
        n = self.n
        if np.isnan(n).any():
            if verbose:
                print("[Health Check] Density field contains NaN.")
            return False
        if np.isinf(n).any():
            if verbose:
                print("[Health Check] Density field contains Inf.")
            return False
        if np.abs(n).max() > 10:
            if verbose:
                print(
                    f"[Health Check] Density field extremely large: max(abs(n)) = {np.abs(n).max():.3e}"
                )
            return False
        return True

    # ------------------------------------------------------------------
    # plot energy curve
    # ------------------------------------------------------------------
    def plot_energy_evolution(
        self, title: str = "Free Energy Evolution", save_path: str = None
    ) -> None:
        if not hasattr(self, "energy_curve") or len(self.energy_curve) == 0:
            print("No energy data recorded. Please run evolve() first.")
            return

        plt.figure(figsize=(6, 4))
        steps = np.arange(0, len(self.energy_curve)) * 100  # 注意每100步保存一次
        plt.plot(steps, self.energy_curve, marker="o", markersize=3)
        plt.xlabel("Steps")
        plt.ylabel("Free Energy")
        plt.title(title)
        plt.grid(True)
        plt.tight_layout()
        if save_path:
            plt.savefig(save_path)
        else:
            plt.show()

    def visualize(
        self,
        title: str = "density",
        cmap: str = "gray",
        save_path: str = None,
        figsize: tuple = (40, 40),
        dpi: int | None = None,
        interpolation: str = "nearest",
        vmin: float | None = None,
        vmax: float | None = None,
        overlay_points: np.ndarray | None = None,
        overlay_radius: float | None = None,
        overlay_color: str = "red",
        overlay_linewidth: float = 2.0,
        overlay_alpha: float = 0.9,
    ):
        fig = plt.figure(figsize=figsize, dpi=dpi)
        fig.patch.set_facecolor('white')
        ax = plt.gca()
        ax.set_facecolor('white')
        extent_for_plot = [self.x_min, self.x_max, self.y_min, self.y_max]
        plt.imshow(
            self.n,
            cmap=cmap,
            origin="lower",
            extent=extent_for_plot,
            interpolation=interpolation,
            vmin=vmin,
            vmax=vmax,
        )
        if overlay_points is not None:
            overlay_points = np.asarray(overlay_points)
            if overlay_points.ndim == 1:
                overlay_points = overlay_points.reshape(1, -1)
            if overlay_points.size:
                overlay_points = overlay_points[:, :2]
                radius = overlay_radius if overlay_radius is not None else 2.0 * self.dx
                for x, y in overlay_points:
                    ax.add_patch(
                        Circle(
                            (float(x), float(y)),
                            radius=radius,
                            fill=False,
                            edgecolor=overlay_color,
                            linewidth=overlay_linewidth,
                            alpha=overlay_alpha,
                        )
                    )
                ax.scatter(
                    overlay_points[:, 0],
                    overlay_points[:, 1],
                    c=overlay_color,
                    s=20,
                    alpha=overlay_alpha,
                )
        plt.colorbar(label="n (density)")
        plt.title(title)
        plt.xlabel("X (dimensionless)")
        plt.ylabel("Y (dimensionless)")
        plt.tight_layout()
        if save_path:
            plt.savefig(save_path, facecolor='white')
        else:
            plt.show()

    # ------------------------------------------------------------------
    # utilities
    # ------------------------------------------------------------------
    def phase_correlation(self) -> float:
        return correlate2d(self.n, self.n0, mode="same", boundary="wrap").max()

    def snapshot(self, title: str = "density") -> None:
        fig = plt.figure(figsize=(40, 40))
        fig.patch.set_facecolor('white')
        ax = plt.gca()
        ax.set_facecolor('white')
        # 正确动态计算 extent
        extent = [0, self.nx * self.dx, 0, self.ny * self.dx]
        plt.imshow(self.n, cmap="binary_r", origin="lower", extent=extent)
        plt.colorbar(label="n")
        plt.title(title)
        plt.tight_layout()
        # plt.show()

    def save_gif(self, fname: str = "xpfc.gif", fps: int = 10) -> None:
        if imageio is None:
            raise RuntimeError("imageio not available – `pip install imageio`.")

        # 保持与visualize方法一致的颜色映射
        # 高密度 -> 白色，低密度 -> 黑色
        imgs = [
            ((f - f.min()) / (f.ptp()) * 255).astype(np.uint8) for f in self.frames
        ]
        imageio.mimsave(fname, [np.stack([i] * 3, axis=2) for i in imgs], fps=fps)

    def plot_energy_comparison(
        model1, model2, label1="Real Seed", label2="Random Seed"
    ):

        steps1, energies1 = zip(*model1.energy_evolution)
        steps2, energies2 = zip(*model2.energy_evolution)

        plt.figure(figsize=(7, 5))
        plt.plot(steps1, energies1, label=label1, lw=2)
        plt.plot(steps2, energies2, label=label2, lw=2, ls="--")
        plt.xlabel("Steps")
        plt.ylabel("Free Energy")
        plt.title("Free Energy Evolution Comparison")
        plt.legend()
        plt.grid(True)
        plt.tight_layout()
        plt.show()
