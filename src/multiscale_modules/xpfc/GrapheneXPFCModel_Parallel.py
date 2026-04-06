"""
并行化的GrapheneXPFCModel实现
与现有GrapheneSimulation完全兼容的接口
"""

import numpy as np
from typing import List, Optional, Tuple
import multiprocessing as mp
import os
import time

# 尝试导入加速库
try:
    import pyfftw
    HAS_PYFFTW = True
except ImportError:
    HAS_PYFFTW = False
    from scipy.fft import fft2, ifft2

try:
    import cupy as cp
    HAS_CUPY = True
except ImportError:
    HAS_CUPY = False

# 导入原始类作为基类
from multiscale_modules.xpfc.GrapheneXPFCModel import GrapheneXPFCModel
from utils.common import _shift_and_rescale_real


class GrapheneXPFCModelParallel(GrapheneXPFCModel):
    """
    并行化的GrapheneXPFCModel
    继承原始类，重写关键计算方法以提高性能
    """
    
    def __init__(self, *args, n_threads: Optional[int] = None, 
                 use_gpu: bool = False, **kwargs):
        """
        初始化并行XPFC模型
        
        额外参数:
            n_threads: FFT线程数，None则自动检测
            use_gpu: 是否使用GPU（需要CuPy）
        """
        # 调用父类初始化
        super().__init__(*args, **kwargs)
        
        # 并行设置
        self.n_threads = n_threads or mp.cpu_count()
        self.use_gpu = use_gpu and HAS_CUPY
        
        # 设置环境变量
        os.environ['OMP_NUM_THREADS'] = str(self.n_threads)
        os.environ['MKL_NUM_THREADS'] = str(self.n_threads)
        os.environ['OPENBLAS_NUM_THREADS'] = str(self.n_threads)
        
        print(f"Initialized Parallel XPFC Model:")
        print(f"  Grid size: {self.shape}")
        print(f"  Threads: {self.n_threads}")
        print(f"  GPU: {'Enabled' if self.use_gpu else 'Disabled'}")
        print(f"  FFT backend: ", end="")
        
        # 初始化FFT
        self._setup_fft()
        
    def _setup_fft(self):
        """设置FFT方法"""
        if self.use_gpu:
            # GPU版本
            self.fft2 = cp.fft.fft2
            self.ifft2 = cp.fft.ifft2
            # 将k空间数组转到GPU
            self.KX = cp.asarray(self.KX)
            self.KY = cp.asarray(self.KY)
            self.K2 = cp.asarray(self.K2)
            self._C2k = cp.asarray(self._C2k)
            self._C3 = [cp.asarray(kernel) for kernel in self._C3]
            print("CuPy (GPU)")
            
        elif HAS_PYFFTW:
            # PyFFTW多线程版本
            shape = self.shape
            
            # 创建FFTW对齐的数组
            # 对于实数到复数的FFT，输出数组的形状不同
            self.fft_input = pyfftw.empty_aligned(shape, dtype='float64')
            # 使用 rfft2 可以提高性能，但为了与scipy兼容，我们使用完整的fft2
            self.fft_output = pyfftw.empty_aligned(shape, dtype='complex128')
            self.ifft_input = pyfftw.empty_aligned(shape, dtype='complex128')
            self.ifft_output = pyfftw.empty_aligned(shape, dtype='complex128')
            
            # 创建FFT计划
            # 使用builders接口，更简单且自动处理数据类型
            self.fft_plan = pyfftw.builders.fft2(
                self.fft_input, 
                threads=self.n_threads,
                planner_effort='FFTW_MEASURE'
            )
            
            self.ifft_plan = pyfftw.builders.ifft2(
                self.fft_output,
                threads=self.n_threads,
                planner_effort='FFTW_MEASURE'  
            )
            
            # 包装函数
            def fft2_pyfftw(x):
                return self.fft_plan(x)
                
            def ifft2_pyfftw(x):
                return self.ifft_plan(x)
                
            self.fft2 = fft2_pyfftw
            self.ifft2 = ifft2_pyfftw
            print(f"PyFFTW ({self.n_threads} threads)")
            
        else:
            # 使用scipy FFT（原始实现）
            from scipy.fft import fft2, ifft2
            self.fft2 = fft2
            self.ifft2 = ifft2
            print("SciPy (single thread)")
            
    def chemical_potential(self, n: np.ndarray) -> np.ndarray:
        """
        优化的化学势计算
        """
        if self.use_gpu:
            # GPU版本
            n_gpu = cp.asarray(n)
            mu_gpu = self._chemical_potential_gpu(n_gpu)
            return cp.asnumpy(mu_gpu)
        else:
            # CPU版本（使用并行化的计算）
            return self._chemical_potential_parallel_cpu(n)
            
    def _chemical_potential_gpu(self, n: 'cp.ndarray') -> 'cp.ndarray':
        """GPU版本的化学势计算"""
        nh = self.fft2(n)

        mu_id = n - 0.5 * self.eta * n**2 + (self.chi / 3.0) * n**3
        mu2_contrib = self.ifft2(self._C2k * nh).real

        mu3_contrib = cp.zeros_like(n)
        if self.X != 0 and self._C3:
            for k3_kernel in self._C3:
                s_val = self.ifft2(k3_kernel * nh).real
                mu3_contrib += (
                    s_val**2
                    + self.ifft2(cp.conj(k3_kernel) * self.fft2(2 * n * s_val)).real
                ) / 3.0

        mu_pfc = mu_id - mu2_contrib + mu3_contrib
        
        # 形态约束（如果启用）
        mu_constraint = 0.0
        if self.morph_constraint_weight > 0:
            constraint_mask_gpu = cp.asarray(self.constraint_mask)
            n0_gpu = cp.asarray(self.n0)
            mu_constraint = (
                self.morph_constraint_weight * constraint_mask_gpu * (n - n0_gpu)
            )
            
        return mu_pfc + mu_constraint
        
    def _chemical_potential_parallel_cpu(self, n: np.ndarray) -> np.ndarray:
        """
        并行CPU版本的化学势计算
        使用向量化和优化的数值计算
        """
        # 使用多线程FFT
        nh = self.fft2(np.asarray(n, dtype=np.float64))

        mu_id = n - 0.5 * self.eta * n**2 + (self.chi / 3.0) * n**3
        mu2_contrib = self.ifft2(self._C2k * nh).real

        mu3_contrib = np.zeros_like(n)
        if self.X != 0 and self._C3:
            for k3_kernel in self._C3:
                s_val = self.ifft2(k3_kernel * nh).real
                mu3_contrib += (
                    s_val**2
                    + self.ifft2(np.conj(k3_kernel) * self.fft2(2 * n * s_val)).real
                ) / 3.0

        mu_pfc = mu_id - mu2_contrib + mu3_contrib
        
        # 形态约束
        mu_constraint = np.zeros_like(n)
        if self.morph_constraint_weight > 0 and hasattr(self, 'constraint_mask'):
            mu_constraint = (
                self.morph_constraint_weight * self.constraint_mask * (n - self.n0)
            )

        return mu_pfc + mu_constraint
        
    def evolve(self, dt: float, steps: int, **kwargs) -> np.ndarray:
        """
        优化的演化方法
        """
        # 记录开始时间
        start_time = time.time()
        
        # 如果使用GPU，转换数据
        if self.use_gpu:
            self.n = cp.asarray(self.n)
            if hasattr(self, 'constraint_mask'):
                self.constraint_mask = cp.asarray(self.constraint_mask)
            if hasattr(self, 'n0'):
                self.n0 = cp.asarray(self.n0)
                
        # 调用父类的evolve方法
        result = super().evolve(dt, steps, **kwargs)
        
        # 如果使用GPU，转换回CPU
        if self.use_gpu:
            self.n = cp.asnumpy(self.n)
            if hasattr(self, 'constraint_mask'):
                self.constraint_mask = cp.asnumpy(self.constraint_mask)
            if hasattr(self, 'n0'):
                self.n0 = cp.asnumpy(self.n0)
            result = cp.asnumpy(result) if isinstance(result, cp.ndarray) else result
            
        # 性能统计
        elapsed = time.time() - start_time
        steps_per_sec = steps / elapsed
        print(f"\nEvolution completed in {elapsed:.2f}s ({steps_per_sec:.1f} steps/s)")
        
        return result
        
    def free_energy(self) -> float:
        """优化的自由能计算"""
        if self.use_gpu and isinstance(self.n, cp.ndarray):
            # GPU版本
            n = self.n
            nh = self.fft2(n)

            Fid = cp.sum(
                0.5 * n**2 - self.eta * n**3 / 6.0 + self.chi * n**4 / 12.0
            )
            F2 = -0.5 * cp.sum(n * self.ifft2(self._C2k * nh).real)
            F3 = 0.0
            if self.X != 0 and self._C3:
                for k3_kernel in self._C3:
                    s_val = self.ifft2(k3_kernel * nh).real
                    F3 += -cp.sum(n * s_val**2) / 3.0

            # 形态约束能量
            F_constraint = 0.0
            if self.morph_constraint_weight > 0:
                F_constraint = 0.5 * self.morph_constraint_weight * cp.sum(
                    self.constraint_mask * (n - self.n0)**2
                )

            total_energy = float((Fid + F2 + F3 + F_constraint).get()) * self.dx**2
            
        else:
            # CPU版本
            total_energy = super().free_energy()
            
        return total_energy


def benchmark_parallel_performance(grid_size: Tuple[int, int] = (512, 512),
                                 steps: int = 1000):
    """
    性能基准测试
    """
    print("="*60)
    print(f"Benchmarking XPFC Performance (Grid: {grid_size}, Steps: {steps})")
    print("="*60)
    
    # 测试参数
    params = {
        "shape": grid_size,
        "dx": 1.0,
        "n_init": None,
        "a0": 1.0,
        "R": 4 * np.pi / np.sqrt(3),
        "X": 2.5,
        "m": 3,
        "eta": 0.25,
        "chi": 0.5,
        "r0_a0_ratio": 1.22604,
        "morphological_constraint_weight": 0.0,
        "vacuum_threshold_for_mask": 0.05,
    }
    
    # 创建初始密度场
    n_init = np.random.randn(*grid_size) * 0.1 + 0.3
    params["n_init"] = n_init
    
    # 演化参数
    evolve_params = {
        "dt": 1e-6,
        "steps": steps,
        "scheme": "semi-implicit",
        "mobility": 1.0,
        "save_every": 0,  # 不保存帧以专注于计算性能
        "verbose": False,
    }
    
    results = []
    
    # 测试原始版本
    print("\n1. Original (SciPy FFT):")
    model = GrapheneXPFCModel(**params)
    start = time.time()
    model.evolve(**evolve_params)
    elapsed = time.time() - start
    results.append(("Original", elapsed))
    print(f"   Time: {elapsed:.2f}s, Rate: {steps/elapsed:.1f} steps/s")
    
    # 测试并行版本
    if HAS_PYFFTW:
        print(f"\n2. Parallel (PyFFTW, {mp.cpu_count()} threads):")
        model = GrapheneXPFCModelParallel(**params, n_threads=mp.cpu_count())
        start = time.time()
        model.evolve(**evolve_params)
        elapsed = time.time() - start
        results.append((f"PyFFTW ({mp.cpu_count()}T)", elapsed))
        print(f"   Time: {elapsed:.2f}s, Rate: {steps/elapsed:.1f} steps/s")
        speedup = results[0][1] / elapsed
        print(f"   Speedup: {speedup:.2f}x")
        
    if HAS_CUPY:
        print("\n3. GPU (CuPy):")
        model = GrapheneXPFCModelParallel(**params, use_gpu=True)
        start = time.time()
        model.evolve(**evolve_params)
        elapsed = time.time() - start
        results.append(("GPU", elapsed))
        print(f"   Time: {elapsed:.2f}s, Rate: {steps/elapsed:.1f} steps/s")
        speedup = results[0][1] / elapsed
        print(f"   Speedup: {speedup:.2f}x")
        
    print("\n" + "="*60)
    print("Summary:")
    for name, time_taken in results:
        print(f"  {name:<20}: {time_taken:>8.2f}s")
    print("="*60)


if __name__ == "__main__":
    # 检查可用的加速选项
    print("Available acceleration options:")
    print(f"  CPU cores: {mp.cpu_count()}")
    print(f"  PyFFTW: {'Yes' if HAS_PYFFTW else 'No'}")
    print(f"  CuPy (GPU): {'Yes' if HAS_CUPY else 'No'}")
    print()
    
    # 运行基准测试
    benchmark_parallel_performance(grid_size=(512, 512), steps=1000)
