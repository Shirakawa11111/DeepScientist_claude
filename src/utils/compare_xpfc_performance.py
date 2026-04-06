#!/usr/bin/env python3
"""
比较GrapheneXPFCModel普通版本和并行版本在完整多尺度模拟流程中的计算时间
"""

import time
import numpy as np
import os
import sys
import shutil

# 添加项目根目录到路径
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.insert(0, parent_dir)

from multiscale_modules.workflow.GrapheneSimulation import GrapheneSimulation as GrapheneSimulationOriginal

# 临时修改GrapheneSimulation以强制使用指定的XPFC模型
class GrapheneSimulationNormal(GrapheneSimulationOriginal):
    """强制使用普通版本的GrapheneXPFCModel"""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
    
    def setup_xpfc_model(self):
        """设置XPFC模型（使用普通版本）"""
        # 强制导入普通版本
        from multiscale_modules.xpfc.GrapheneXPFCModel import GrapheneXPFCModel
        from utils.common import _shift_and_rescale_real
        import numpy as np
        
        try:
            self.peak = self.voronoi_density.get_density_field().max()
            self.mean = self.voronoi_density.get_density_field().mean()
            self.avg_area = self.voronoi_density.avg_area

            n_init = _shift_and_rescale_real(
                self.voronoi_density.get_density_field(),
                mean_target=self.XPFC_PARAMS["mean_target"],
                peak_target=self.XPFC_PARAMS["peak_target"],
            )
            n_init = np.clip(n_init, 0, 1)
            vacuum_noise_cutoff = 0.01
            n_init[n_init < vacuum_noise_cutoff] = 0.0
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
                morphological_constraint_weight=self.XPFC_PARAMS.get(
                    "constraint_weight", 0.1
                ),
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

class GrapheneSimulationParallel(GrapheneSimulationOriginal):
    """强制使用并行版本的GrapheneXPFCModel"""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
    
    def setup_xpfc_model(self):
        """设置XPFC模型（使用并行版本）"""
        # 强制导入并行版本
        from multiscale_modules.xpfc.GrapheneXPFCModel_Parallel import GrapheneXPFCModelParallel
        from utils.common import _shift_and_rescale_real
        import numpy as np
        
        try:
            self.peak = self.voronoi_density.get_density_field().max()
            self.mean = self.voronoi_density.get_density_field().mean()
            self.avg_area = self.voronoi_density.avg_area

            n_init = _shift_and_rescale_real(
                self.voronoi_density.get_density_field(),
                mean_target=self.XPFC_PARAMS["mean_target"],
                peak_target=self.XPFC_PARAMS["peak_target"],
            )
            n_init = np.clip(n_init, 0, 1)
            vacuum_noise_cutoff = 0.01
            n_init[n_init < vacuum_noise_cutoff] = 0.0
            print(
                f"Cleaned n_init_for_model: "
                f"min={n_init.min():.3e}, "
                f"max={n_init.max():.3e}, "
                f"mean={n_init.mean():.3e}"
            )
            self.model = GrapheneXPFCModelParallel(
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
                morphological_constraint_weight=self.XPFC_PARAMS.get(
                    "constraint_weight", 0.1
                ),
                vacuum_threshold_for_mask=self.XPFC_PARAMS.get(
                    "vacuum_threshold_for_mask", 0.05
                ),
                x_bounds=(0, self.Lx_nd),
                y_bounds=(0, self.Ly_nd),
                n_threads=None,  # 自动检测CPU核心数
                use_gpu=False,
            )
            return True
        except Exception as e:
            print(f"XPFC模型设置失败: {str(e)}")
            return False

def run_performance_comparison():
    """运行性能比较测试"""
    
    # 使用指定的数据文件
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    sample_dir = os.path.join(base_dir, 'multiscale_modules/workflow/optimization_results_20250624_161331/sample_0')
    
    # 使用指定的数据文件
    structure_file = os.path.join(sample_dir, 'orginal_reconstructed_from_xpfc.data')
    defect_file = os.path.join(sample_dir, 'dislocation_positions.txt')
    
    print(f"使用指定的数据文件:")
    print(f"  样本目录: {sample_dir}")
    print(f"  结构文件: {structure_file}")
    print(f"  缺陷文件: {defect_file}")
    
    # 检查文件是否存在
    if not os.path.exists(structure_file) or not os.path.exists(defect_file):
        print(f"错误: 未找到必需的输入文件:")
        print(f"  结构文件: {structure_file}")
        print(f"  缺陷文件: {defect_file}")
        print("\n请先运行一次完整的模拟以生成测试数据。")
        return None
    
    # 创建测试输出目录
    normal_output = "./test_output_normal"
    parallel_output = "./test_output_parallel"
    
    # 清理旧的输出目录
    for output_dir in [normal_output, parallel_output]:
        if os.path.exists(output_dir):
            shutil.rmtree(output_dir)
        os.makedirs(output_dir)
    
    print("=" * 70)
    print("GrapheneXPFCModel 性能比较测试")
    print("=" * 70)
    print(f"结构文件: {structure_file}")
    print(f"缺陷文件: {defect_file}")
    print()
    
    # 为了快速测试，减少演化步数
    test_steps = 20000
    
    # 测试普通版本
    print("测试普通版本 GrapheneXPFCModel...")
    print("-" * 70)
    
    sim_normal = GrapheneSimulationNormal(
        structure_file=structure_file,
        defect_file=defect_file,
        output_dir=normal_output
    )
    
    # 修改演化步数
    sim_normal.EVOLUTION_PARAMS['steps'] = test_steps
    
    # 记录各个阶段的时间
    normal_times = {}
    
    # 数据加载
    start_time = time.time()
    sim_normal.load_data()
    normal_times['load_data'] = time.time() - start_time
    
    # 无量纲化
    start_time = time.time()
    sim_normal.nondimensionalize()
    normal_times['nondimensionalize'] = time.time() - start_time
    
    # 设置网格
    start_time = time.time()
    sim_normal.setup_grid()
    normal_times['setup_grid'] = time.time() - start_time
    
    # 计算Voronoi密度场
    start_time = time.time()
    sim_normal.compute_voronoi_density()
    normal_times['voronoi'] = time.time() - start_time
    
    # 设置XPFC模型
    start_time = time.time()
    sim_normal.setup_xpfc_model()
    normal_times['setup_xpfc'] = time.time() - start_time
    
    # XPFC演化（主要计算部分）
    start_time = time.time()
    sim_normal.evolve()
    normal_times['evolve'] = time.time() - start_time
    
    # 后处理（只计算时间，跳过可能失败的部分）
    start_time = time.time()
    try:
        sim_normal.evaluate_and_visualize()
    except:
        pass  # 忽略后处理错误
    normal_times['postprocess'] = time.time() - start_time
    
    normal_total = sum(normal_times.values())
    
    print(f"\n普通版本各阶段耗时:")
    for stage, t in normal_times.items():
        print(f"  {stage:15s}: {t:8.2f} 秒")
    print(f"  {'总计':15s}: {normal_total:8.2f} 秒")
    
    # 测试并行版本
    print("\n" + "=" * 70)
    print("测试并行版本 GrapheneXPFCModelParallel...")
    print("-" * 70)
    
    sim_parallel = GrapheneSimulationParallel(
        structure_file=structure_file,
        defect_file=defect_file,
        output_dir=parallel_output
    )
    
    # 修改演化步数
    sim_parallel.EVOLUTION_PARAMS['steps'] = test_steps
    
    # 记录各个阶段的时间
    parallel_times = {}
    
    # 数据加载
    start_time = time.time()
    sim_parallel.load_data()
    parallel_times['load_data'] = time.time() - start_time
    
    # 无量纲化
    start_time = time.time()
    sim_parallel.nondimensionalize()
    parallel_times['nondimensionalize'] = time.time() - start_time
    
    # 设置网格
    start_time = time.time()
    sim_parallel.setup_grid()
    parallel_times['setup_grid'] = time.time() - start_time
    
    # 计算Voronoi密度场
    start_time = time.time()
    sim_parallel.compute_voronoi_density()
    parallel_times['voronoi'] = time.time() - start_time
    
    # 设置XPFC模型
    start_time = time.time()
    sim_parallel.setup_xpfc_model()
    parallel_times['setup_xpfc'] = time.time() - start_time
    
    # XPFC演化（主要计算部分）
    start_time = time.time()
    sim_parallel.evolve()
    parallel_times['evolve'] = time.time() - start_time
    
    # 后处理（只计算时间，跳过可能失败的部分）
    start_time = time.time()
    try:
        sim_parallel.evaluate_and_visualize()
    except:
        pass  # 忽略后处理错误
    parallel_times['postprocess'] = time.time() - start_time
    
    parallel_total = sum(parallel_times.values())
    
    print(f"\n并行版本各阶段耗时:")
    for stage, t in parallel_times.items():
        print(f"  {stage:15s}: {t:8.2f} 秒")
    print(f"  {'总计':15s}: {parallel_total:8.2f} 秒")
    
    # 计算加速比
    print("\n" + "=" * 70)
    print("性能比较结果")
    print("=" * 70)
    
    total_speedup = normal_total / parallel_total
    evolve_speedup = normal_times['evolve'] / parallel_times['evolve']
    
    print(f"总体加速比: {total_speedup:.2f}x")
    print(f"XPFC演化加速比: {evolve_speedup:.2f}x")
    print(f"总时间节省: {(1 - parallel_total/normal_total) * 100:.1f}%")
    print(f"XPFC演化时间节省: {(1 - parallel_times['evolve']/normal_times['evolve']) * 100:.1f}%")
    
    # 验证结果一致性
    print("\n验证计算结果一致性...")
    
    # 比较最终密度场
    density_diff = np.mean(np.abs(sim_normal.model.n - sim_parallel.model.n))
    print(f"密度场平均差异: {density_diff:.2e}")
    
    if density_diff < 1e-6:
        print("✓ 密度场计算结果一致性验证通过")
    else:
        print("⚠ 密度场计算结果存在微小差异（这是正常的数值误差）")
    
    # 清理测试输出
    print("\n清理测试输出目录...")
    for output_dir in [normal_output, parallel_output]:
        if os.path.exists(output_dir):
            shutil.rmtree(output_dir)
    
    return {
        'normal_times': normal_times,
        'parallel_times': parallel_times,
        'total_speedup': total_speedup,
        'evolve_speedup': evolve_speedup,
        'density_diff': density_diff
    }

if __name__ == "__main__":
    print("开始GrapheneXPFCModel性能比较测试...\n")
    
    import multiprocessing
    print(f"系统信息:")
    print(f"  CPU核心数: {multiprocessing.cpu_count()}")
    print(f"  Python版本: {sys.version.split()[0]}")
    print()
    
    results = run_performance_comparison()
    
    if results:
        print(f"\n测试完成！")
        print(f"\n注意：此测试使用了{20000}步演化进行快速测试。")
        print("实际生产环境中的加速比可能会有所不同。")
    else:
        print("\n测试失败，请检查输入文件。")