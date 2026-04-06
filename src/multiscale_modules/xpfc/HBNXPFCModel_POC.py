from __future__ import annotations

from typing import List, Optional, Type

import numpy as np

try:
    from multiscale_modules.xpfc.GrapheneXPFCModel_Parallel import GrapheneXPFCModelParallel as _StructuralXPFC
except ImportError:
    from multiscale_modules.xpfc.GrapheneXPFCModel import GrapheneXPFCModel as _StructuralXPFC


class HBNXPFCModelPOC:
    """
    Minimal proof-of-concept binary extension:

    - n: structural total density field, evolved with the current scalar XPFC model
    - eta: chemistry/sub-lattice occupancy field, default frozen

    This class is intentionally asymmetric: only the structural field is evolved
    by the existing XPFC solver. The chemistry field is carried along and can be
    frozen or lightly diffused, but it does not yet feed back into the structural
    free energy.
    """

    def __init__(
        self,
        *,
        shape: tuple[int, int],
        dx: float,
        n_init: np.ndarray,
        eta_init: np.ndarray,
        a0: float,
        R: float,
        X: float,
        m: int,
        eta: float,
        chi: float,
        r0_a0_ratio: float,
        morphological_constraint_weight: float = 0.0,
        vacuum_threshold_for_mask: float = 0.05,
        x_bounds: tuple[float, float] = (0.0, 1.0),
        y_bounds: tuple[float, float] = (0.0, 1.0),
        eta_evolution_mode: str = "frozen",
        eta_diffusivity: float = 0.0,
        eta_constraint_weight: float = 0.0,
        structural_model_class: Type[_StructuralXPFC] | None = None,
    ) -> None:
        if eta_init.shape != shape:
            raise ValueError(
                f"eta_init shape {eta_init.shape} mismatch with grid shape {shape}"
            )

        structural_cls = structural_model_class or _StructuralXPFC
        self.structural_model = structural_cls(
            shape=shape,
            dx=dx,
            n_init=n_init,
            a0=a0,
            R=R,
            X=X,
            m=m,
            eta=eta,
            chi=chi,
            r0_a0_ratio=r0_a0_ratio,
            morphological_constraint_weight=morphological_constraint_weight,
            vacuum_threshold_for_mask=vacuum_threshold_for_mask,
            x_bounds=x_bounds,
            y_bounds=y_bounds,
        )
        self.shape = shape
        self.dx = dx
        self.n = self.structural_model.n
        self.n0 = self.structural_model.n0
        self.eta = eta_init.astype(np.float64).copy()
        self.eta0 = self.eta.copy()
        self.eta_evolution_mode = eta_evolution_mode
        self.eta_diffusivity = float(eta_diffusivity)
        self.eta_constraint_weight = float(eta_constraint_weight)
        self.eta_frames: List[np.ndarray] = [self.eta.copy()]
        self.frames = self.structural_model.frames
        self.energy_curve = self.structural_model.energy_curve

    def __getattr__(self, name):
        return getattr(self.structural_model, name)

    def _eta_laplacian(self, field: np.ndarray) -> np.ndarray:
        return (
            np.roll(field, 1, axis=0)
            + np.roll(field, -1, axis=0)
            + np.roll(field, 1, axis=1)
            + np.roll(field, -1, axis=1)
            - 4.0 * field
        ) / (self.dx**2)

    def _evolve_eta(self, dt: float, steps: int, save_every: int = 100) -> None:
        if self.eta_evolution_mode == "frozen":
            if save_every > 0 and steps > 0:
                n_saves = max(1, steps // save_every)
                self.eta_frames = [self.eta.copy() for _ in range(n_saves + 1)]
            return

        if self.eta_evolution_mode != "laplacian_smooth":
            raise ValueError(f"Unsupported eta_evolution_mode: {self.eta_evolution_mode}")

        eta_field = self.eta.copy()
        self.eta_frames = [eta_field.copy()]
        for step in range(1, steps + 1):
            lap = self._eta_laplacian(eta_field)
            eta_field = eta_field + self.eta_diffusivity * dt * lap
            if self.eta_constraint_weight > 0.0:
                eta_field += self.eta_constraint_weight * dt * (self.eta0 - eta_field)
            eta_field = np.clip(eta_field, -1.0, 1.0)
            if save_every > 0 and step % save_every == 0:
                self.eta_frames.append(eta_field.copy())
        if not np.array_equal(self.eta_frames[-1], eta_field):
            self.eta_frames.append(eta_field.copy())
        self.eta = eta_field

    def evolve(
        self,
        dt: float,
        steps: int,
        scheme: str = "semi-implicit",
        mobility: float = 1.0,
        save_every: int = 100,
        corr_every: int = 200,
        verbose: bool = True,
        noise_level: float = 0.0,
        activate_C3_step: int = 0,
    ) -> np.ndarray:
        self.structural_model.evolve(
            dt=dt,
            steps=steps,
            scheme=scheme,
            mobility=mobility,
            save_every=save_every,
            corr_every=corr_every,
            verbose=verbose,
            noise_level=noise_level,
            activate_C3_step=activate_C3_step,
        )
        self.n = self.structural_model.n
        self.frames = self.structural_model.frames
        self.energy_curve = self.structural_model.energy_curve
        self._evolve_eta(dt=dt, steps=steps, save_every=save_every)
        return self.n

    def free_energy(self) -> float:
        structural_energy = float(self.structural_model.free_energy())
        eta_regularization = 0.0
        if self.eta_constraint_weight > 0.0:
            eta_regularization = 0.5 * self.eta_constraint_weight * np.sum(
                (self.eta - self.eta0) ** 2
            ) * self.dx**2
        return structural_energy + float(eta_regularization)

