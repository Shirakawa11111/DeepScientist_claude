import numpy as np


def _shift_and_rescale_real(
    n: np.ndarray, mean_target: float, peak_target: float
) -> np.ndarray:
    """
    在实空间对场做平移＋缩放：
      1. 平移到零均值
      2. 缩放到指定峰值 (max - mean)
      3. 平移到指定 mean_target
    """
    mu = n.mean()
    mx = n.max()
    if mx == mu:
        return np.full_like(n, mean_target)
    scale = (peak_target - mean_target) / (mx - mu)
    return (n - mu) * scale + mean_target
