"""
石墨烯弯曲测试分析模块
"""

import re
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from typing import List, Tuple, Optional
import os


class BendingAnalyzer:
    """石墨烯弯曲测试数据分析器"""

    def __init__(self, output_dir: str = "/home/rc/BO/20250612-2/src/results/output/"):
        self.output_dir = output_dir
        self.log_file = os.path.join(output_dir, "graphene_bending.lammps")
        self.processed_file = os.path.join(output_dir, "bending_processed_data.txt")

    def extract_last_lines_from_log(self) -> None:
        """从LAMMPS日志文件中提取每个表格的最后一行数据"""
        if not os.path.exists(self.log_file):
            raise FileNotFoundError(f"日志文件不存在: {self.log_file}")

        try:
            with open(self.log_file, "r") as f:
                lines = f.readlines()

            # 定义表头的正则表达式
            header_pattern = re.compile(
                r".*Step\s+v_Fz\s+Temp\s+Lx\s+Ly\s+Lz.*", re.IGNORECASE
            )

            # 存储结果
            results = []
            current_header = None
            current_table = []

            for line in lines:
                line = line.strip()

                # 检查是否为表头行
                if header_pattern.match(line):
                    # 保存前一个表格的最后一行
                    if current_header is not None and current_table:
                        results.append((current_header, current_table[-1]))
                        current_table = []
                    current_header = line
                    continue

                # 处理数据行
                if current_header is not None:
                    if re.match(r"^-?\d", line):
                        current_table.append(line)
                    elif line == "":
                        # 空行表示表格结束
                        if current_table:
                            results.append((current_header, current_table[-1]))
                            current_table = []
                        current_header = None

            # 处理文件末尾的表格
            if current_header is not None and current_table:
                results.append((current_header, current_table[-1]))

            # 写入处理后的文件
            with open(self.processed_file, "w") as f:
                f.write(
                    "Step       v_Fz              Temp            Lx             Ly             Lz\n"
                )
                for header, last_line in results:
                    f.write(last_line + "\n")

            print(f"成功提取 {len(results)} 行数据到: {self.processed_file}")

        except Exception as e:
            raise RuntimeError(f"提取数据失败: {e}")

    def process_2d_model_nonlinear(
        self,
        nsteps: int = 300,
        delta: float = 0.05,
        effective_length: float = 23.2,
        loaded_width: float = 2.5,
        L: float = 117.0,
        fit_points: int = 10,
        thickness: float = 3.35,
        detect_nonlinearity: bool = True,
    ) -> Tuple[pd.DataFrame, float, float, float, dict]:
        """
        使用2D膜理论处理弯曲数据，包含非线性检测

        参数:
            nsteps: 加载步数
            delta: 每步加载位移 (Å)
            effective_length: 有效长度 (Å)
            loaded_width: 加载区域宽度 (Å)
            L: 支撑跨度 (Å)
            fit_points: 弹性区拟合数据点数
            thickness: 石墨烯厚度 (Å)
            detect_nonlinearity: 是否检测非线性

        返回:
            data: 处理后的数据框
            slope: 弹性区斜率 dM/dδ (eV/Å)
            kappa2D: 2D弯曲刚度 (eV)
            M_max: 最大弯矩 (eV)
            nonlinear_info: 非线性信息字典
        """
        if not os.path.exists(self.processed_file):
            raise FileNotFoundError(f"处理后的数据文件不存在: {self.processed_file}")

        try:
            # 读取数据
            data = pd.read_csv(self.processed_file, sep=r"\s+")

            if data.empty:
                raise ValueError("数据文件为空")

            # 构造累计加载位移
            N = len(data)
            displacement = np.linspace(0, delta * (N - 1), N)
            data["Displacement"] = displacement

            # 计算受力面积（2D情况下不考虑厚度）
            A_loaded = loaded_width  # 单位：Å
            data["Area"] = A_loaded

            # v_Fz 是总力，单位 eV/Å
            data["TotalForce"] = data["v_Fz"]
            
            # 计算应力（力除以加载面积）
            # 加载区域的实际面积 = loaded_width × Ly（系统宽度）
            # 从日志文件中，Ly = 93.359033 Å
            Ly = 93.359033  # 系统在y方向的宽度
            loading_area = loaded_width * Ly  # 加载区域面积 (Å²)
            data["Stress"] = data["TotalForce"] / loading_area  # 应力 (eV/Å³)

            # 计算曲率 (对于固定-固定梁的小变形近似)
            # κ ≈ 8δ/L²
            data["Curvature"] = 8 * data["Displacement"] / (L**2)
            
            # 计算总弯曲能量
            # 使用梯形法则积分: E_total = ∫F·dδ
            total_energy = [0]  # 初始能量为0
            for i in range(1, len(data)):
                avg_force = (data["TotalForce"].iloc[i] + data["TotalForce"].iloc[i-1]) / 2
                d_displacement = data["Displacement"].iloc[i] - data["Displacement"].iloc[i-1]
                d_energy = avg_force * d_displacement  # 能量增量 (eV)
                total_energy.append(total_energy[-1] + d_energy)
            
            data["TotalEnergy"] = total_energy  # 总能量 (eV)
            
            # 计算能量密度（总能量除以系统面积）
            # 系统总面积 = Lx × Ly
            Lx = 145.81804  # 从日志文件
            system_area = Lx * Ly
            data["EnergyDensity"] = np.array(total_energy) / system_area  # eV/Å²
            
            # 非线性检测
            nonlinear_info = {}
            if detect_nonlinearity:
                # 计算力-位移曲线的二阶导数来检测非线性
                force = data["TotalForce"].values
                disp = data["Displacement"].values
                
                # 平滑数据并计算导数
                from scipy.ndimage import gaussian_filter1d
                force_smooth = gaussian_filter1d(force, sigma=2)
                
                # 计算一阶和二阶导数
                dF_dd = np.gradient(force_smooth, disp)
                d2F_dd2 = np.gradient(dF_dd, disp)
                
                # 检测非线性开始点（二阶导数显著偏离0）
                threshold = np.std(d2F_dd2[:10]) * 3  # 使用前10个点的标准差作为阈值
                nonlinear_indices = np.where(np.abs(d2F_dd2) > threshold)[0]
                
                if len(nonlinear_indices) > 0:
                    nonlinear_start_idx = nonlinear_indices[0]
                    nonlinear_info["nonlinear_start_displacement"] = disp[nonlinear_start_idx]
                    nonlinear_info["nonlinear_start_curvature"] = data["Curvature"].iloc[nonlinear_start_idx]
                    nonlinear_info["linear_range_points"] = nonlinear_start_idx
                else:
                    nonlinear_info["linear_range_points"] = len(data)
                
                # 自适应选择拟合范围
                if nonlinear_info["linear_range_points"] < fit_points:
                    fit_points = max(5, nonlinear_info["linear_range_points"] - 2)
                    print(f"检测到非线性，调整拟合点数为: {fit_points}")
            
            # 弯曲刚度分析：U = 0.5 * κ² * D
            # 其中 U 是能量密度，κ 是曲率，D 是弯曲刚度
            if len(data) < fit_points:
                raise ValueError(f"数据点不足: 需要至少 {fit_points} 个点进行拟合")

            # 在弹性区域内拟合
            elastic_data = data.iloc[5:fit_points+5]  # 跳过初始点以避免数值误差
            curvature_squared = elastic_data["Curvature"] ** 2
            energy_density_fit = elastic_data["EnergyDensity"]
            
            # 线性拟合 U vs κ²，斜率为 0.5 * D
            coeffs = np.polyfit(curvature_squared, energy_density_fit, 1)
            kappa2D = 2 * coeffs[0]  # 2D弯曲刚度 (eV)
            
            # 计算拟合质量
            residuals = energy_density_fit - (coeffs[0] * curvature_squared + coeffs[1])
            ss_res = np.sum(residuals**2)
            ss_tot = np.sum((energy_density_fit - np.mean(energy_density_fit))**2)
            r_squared = 1 - (ss_res / ss_tot) if ss_tot > 0 else 0
            
            nonlinear_info["fit_r_squared"] = r_squared
            nonlinear_info["fit_coeffs"] = coeffs
            
            # 计算弯矩用于兼容性和可视化
            # 对于点载荷，弯矩 M = F * L / 8
            data["BendingMoment"] = data["TotalForce"] * (L / 8.0)
            slope = kappa2D * 8 / (L**2)  # 等效斜率，用于兼容旧接口
            
            # 最大弯矩和弯曲强度分析
            max_force_idx = data["TotalForce"].idxmax()
            M_max = data["BendingMoment"].iloc[max_force_idx]
            
            # 添加额外信息
            data["CriticalDisplacement"] = data["Displacement"].iloc[max_force_idx]
            data["CriticalCurvature"] = data["Curvature"].iloc[max_force_idx]
            data["MaxForce"] = data["TotalForce"].iloc[max_force_idx]
            data["MaxStress"] = data["Stress"].iloc[max_force_idx]

            return data, slope, kappa2D, M_max, nonlinear_info

        except Exception as e:
            raise RuntimeError(f"2D模型处理失败: {e}")

    def process_2d_model(
        self,
        nsteps: int = 300,
        delta: float = 0.05,
        effective_length: float = 23.2,
        loaded_width: float = 2.5,
        L: float = 117.0,
        fit_points: int = 10,
        thickness: float = 3.35,
    ) -> Tuple[pd.DataFrame, float, float, float]:
        """
        使用2D膜理论处理弯曲数据

        参数:
            nsteps: 加载步数
            delta: 每步加载位移 (Å)
            effective_length: 有效长度 (Å)
            loaded_width: 加载区域宽度 (Å)
            L: 支撑跨度 (Å)
            fit_points: 弹性区拟合数据点数
            thickness: 石墨烯厚度 (Å)

        返回:
            data: 处理后的数据框
            slope: 弹性区斜率 dM/dδ (eV/Å)
            kappa2D: 2D弯曲刚度 (eV)
            M_max: 最大弯矩 (eV)
        """
        if not os.path.exists(self.processed_file):
            raise FileNotFoundError(f"处理后的数据文件不存在: {self.processed_file}")

        try:
            # 读取数据
            data = pd.read_csv(self.processed_file, sep=r"\s+")

            if data.empty:
                raise ValueError("数据文件为空")

            # 构造累计加载位移
            N = len(data)
            displacement = np.linspace(0, delta * (N - 1), N)
            data["Displacement"] = displacement

            # 计算受力面积（2D情况下不考虑厚度）
            A_loaded = loaded_width  # 单位：Å
            data["Area"] = A_loaded

            # v_Fz 是总力，单位 eV/Å
            data["TotalForce"] = data["v_Fz"]
            
            # 计算应力（力除以加载面积）
            # 加载区域的实际面积 = loaded_width × Ly（系统宽度）
            # 从日志文件中，Ly = 93.359033 Å
            Ly = 93.359033  # 系统在y方向的宽度
            loading_area = loaded_width * Ly  # 加载区域面积 (Å²)
            data["Stress"] = data["TotalForce"] / loading_area  # 应力 (eV/Å³)

            # 计算曲率 (对于固定-固定梁的小变形近似)
            # κ ≈ 8δ/L²
            data["Curvature"] = 8 * data["Displacement"] / (L**2)
            
            # 计算总弯曲能量
            # 使用梯形法则积分: E_total = ∫F·dδ
            total_energy = [0]  # 初始能量为0
            for i in range(1, len(data)):
                avg_force = (data["TotalForce"].iloc[i] + data["TotalForce"].iloc[i-1]) / 2
                d_displacement = data["Displacement"].iloc[i] - data["Displacement"].iloc[i-1]
                d_energy = avg_force * d_displacement  # 能量增量 (eV)
                total_energy.append(total_energy[-1] + d_energy)
            
            data["TotalEnergy"] = total_energy  # 总能量 (eV)
            
            # 计算能量密度（总能量除以系统面积）
            # 系统总面积 = Lx × Ly
            Lx = 145.81804  # 从日志文件
            system_area = Lx * Ly
            data["EnergyDensity"] = np.array(total_energy) / system_area  # eV/Å²
            
            # 弯曲刚度分析：U = 0.5 * κ² * D
            # 其中 U 是能量密度，κ 是曲率，D 是弯曲刚度
            if len(data) < fit_points:
                raise ValueError(f"数据点不足: 需要至少 {fit_points} 个点进行拟合")

            # 在弹性区域内拟合
            elastic_data = data.iloc[5:fit_points+5]  # 跳过初始点以避免数值误差
            curvature_squared = elastic_data["Curvature"] ** 2
            energy_density_fit = elastic_data["EnergyDensity"]
            
            # 线性拟合 U vs κ²，斜率为 0.5 * D
            coeffs = np.polyfit(curvature_squared, energy_density_fit, 1)
            kappa2D = 2 * coeffs[0]  # 2D弯曲刚度 (eV)
            
            # 计算弯矩用于兼容性和可视化
            # 对于点载荷，弯矩 M = F * L / 8
            data["BendingMoment"] = data["TotalForce"] * (L / 8.0)
            slope = kappa2D * 8 / (L**2)  # 等效斜率，用于兼容旧接口
            
            # 最大弯矩和弯曲强度分析
            max_force_idx = data["TotalForce"].idxmax()
            M_max = data["BendingMoment"].iloc[max_force_idx]
            
            # 添加额外信息
            data["CriticalDisplacement"] = data["Displacement"].iloc[max_force_idx]
            data["CriticalCurvature"] = data["Curvature"].iloc[max_force_idx]
            data["MaxForce"] = data["TotalForce"].iloc[max_force_idx]
            data["MaxStress"] = data["Stress"].iloc[max_force_idx]

            return data, slope, kappa2D, M_max

        except Exception as e:
            raise RuntimeError(f"2D模型处理失败: {e}")

    def create_bending_plots(
        self,
        data: pd.DataFrame,
        slope: float,
        fit_points: int = 10,
        save_path: Optional[str] = None,
    ) -> None:
        """生成弯曲分析图表"""
        try:
            plt.figure(figsize=(16, 10))

            # 1. Force-Displacement Curve
            plt.subplot(2, 2, 1)
            # Check which force column exists
            force_col = "TotalForce" if "TotalForce" in data.columns else "Force"
            plt.plot(
                data["Displacement"],
                data[force_col],
                "o-",
                color="blue",
                label="Force-Displacement Data",
                linewidth=2,
                markersize=4,
            )
            if "CriticalDisplacement" in data.columns:
                critical_disp = data["CriticalDisplacement"].iloc[0]
                plt.axvline(
                    critical_disp,
                    color="red",
                    linestyle="--",
                    label=f"Critical Displacement: {critical_disp:.2f} Å",
                )
            plt.xlabel("Displacement (Å)")
            plt.ylabel("Force (eV/Å²)")
            plt.title("Force-Displacement Curve (Bending Strength Analysis)")
            plt.legend()
            plt.grid(True, alpha=0.3)

            # 2. Energy Density vs Curvature Squared
            plt.subplot(2, 2, 2)
            curvature_squared = data["Curvature"] ** 2
            plt.plot(
                curvature_squared * 1e6,  # Convert units for display
                data["EnergyDensity"],
                "o",
                color="green",
                label="Data Points",
                markersize=4,
            )
            
            # Add fitting line (elastic region)
            elastic_data = data.iloc[5:fit_points+5]
            elastic_curvature_sq = elastic_data["Curvature"] ** 2
            elastic_energy = elastic_data["EnergyDensity"]
            coeffs = np.polyfit(elastic_curvature_sq, elastic_energy, 1)
            fit_x = np.linspace(0, elastic_curvature_sq.max(), 100)
            fit_y = coeffs[0] * fit_x + coeffs[1]
            plt.plot(
                fit_x * 1e6,
                fit_y,
                "r--",
                label=f"Fit: D = {2*coeffs[0]:.2f} eV",
                linewidth=2,
            )
            
            plt.xlabel("Curvature Squared (×10⁻⁶ 1/Å²)")
            plt.ylabel("Energy Density (eV/Å²)")
            plt.title("Bending Energy Density vs Curvature Squared")
            plt.legend()
            plt.grid(True, alpha=0.3)

            # 3. Bending Moment vs Displacement Curve
            plt.subplot(2, 2, 3)
            plt.plot(
                data["Displacement"],
                data["BendingMoment"],
                "o-",
                color="red",
                label="Bending Moment Data",
                linewidth=2,
                markersize=4,
            )
            plt.xlabel("Displacement (Å)")
            plt.ylabel("Bending Moment (eV)")
            plt.title("Bending Moment vs Displacement")
            plt.legend()
            plt.grid(True, alpha=0.3)

            # 4. Curvature vs Displacement
            plt.subplot(2, 2, 4)
            plt.plot(
                data["Displacement"],
                data["Curvature"] * 1000,  # Convert to 1/nm
                "o-",
                color="purple",
                linewidth=2,
                markersize=4,
            )
            plt.xlabel("Displacement (Å)")
            plt.ylabel("Curvature (1/nm)")
            plt.title("Curvature vs Displacement")
            plt.grid(True, alpha=0.3)

            plt.tight_layout()

            if save_path is None:
                save_path = os.path.join(self.output_dir, "bending_analysis.png")

            plt.savefig(save_path, dpi=300, bbox_inches="tight")
            print(f"弯曲分析图表已保存: {save_path}")
            plt.close()  # 释放内存

        except Exception as e:
            raise RuntimeError(f"生成图表失败: {e}")

    def analyze(
        self,
        nsteps: int = 300,
        delta: float = 0.05,
        effective_length: float = 23.2,
        loaded_width: float = 2.5,
        L: float = 117.0,
        fit_points: int = 10,
        use_nonlinear_detection: bool = True,
    ) -> dict:
        """执行完整的弯曲分析流程"""
        try:
            print("开始弯曲分析...")

            # 1. 提取数据
            self.extract_last_lines_from_log()

            # 2. 处理数据
            thickness = 3.35  # 石墨烯厚度
            
            if use_nonlinear_detection:
                # 使用非线性检测的新方法
                data, slope, kappa2D, M_max, nonlinear_info = self.process_2d_model_nonlinear(
                    nsteps, delta, effective_length, loaded_width, L, fit_points, thickness, True
                )
            else:
                # 使用原始方法
                data, slope, kappa2D, M_max = self.process_2d_model(
                    nsteps, delta, effective_length, loaded_width, L, fit_points, thickness
                )
                nonlinear_info = {}

            print(f"成功处理 {len(data)} 个数据点")

            # 3. 生成图表
            self.create_bending_plots(data, slope, fit_points)

            # 4. 返回结果
            results = {
                "slope_dM_dd": slope,
                "bending_rigidity_2D": kappa2D,
                "bending_rigidity_3D": kappa2D / thickness,  # 3D弯曲刚度
                "max_bending_moment": M_max,
                "data_points": len(data),
                "max_displacement": data["Displacement"].max(),
                "max_force": data["MaxForce"].iloc[0],
                "critical_displacement": data["CriticalDisplacement"].iloc[0],
                "critical_curvature": data["CriticalCurvature"].iloc[0],
                "thickness": thickness,
            }
            
            # 添加非线性信息（如果有）
            if nonlinear_info:
                results["nonlinear_info"] = nonlinear_info

            print(f"弯曲分析完成:")
            print(f"  基于能量-曲率关系的弯曲刚度计算:")
            print(f"    2D弯曲刚度 (D₂D): {kappa2D:.4f} eV")
            print(f"    3D弯曲刚度 (D₃D): {results['bending_rigidity_3D']:.4f} eV/Å")
            
            if nonlinear_info:
                print(f"  非线性检测:")
                if "nonlinear_start_displacement" in nonlinear_info:
                    print(f"    非线性开始位移: {nonlinear_info['nonlinear_start_displacement']:.2f} Å")
                    print(f"    非线性开始曲率: {nonlinear_info['nonlinear_start_curvature']:.4f} 1/Å")
                print(f"    拟合R²: {nonlinear_info.get('fit_r_squared', 0):.4f}")
                
            print(f"  弯曲强度分析:")
            print(f"    最大力: {results['max_force']:.4f} eV/Å²")
            print(f"    临界位移: {results['critical_displacement']:.2f} Å")
            print(f"    临界曲率: {results['critical_curvature']:.4f} 1/Å ({results['critical_curvature']*1000:.2f} 1/nm)")
            print(f"  数据点数: {results['data_points']}")

            return results

        except Exception as e:
            print(f"弯曲分析失败: {e}")
            raise


def run_bending_analysis(output_dir: str = "./output", **kwargs) -> dict:
    """便利函数：运行弯曲分析"""
    analyzer = BendingAnalyzer(output_dir)
    return analyzer.analyze(**kwargs)


if __name__ == "__main__":
    # 独立运行测试
    try:
        # 使用正确的输出目录路径
        output_dir = "/home/rc/BO/20250612-2/src/results/output/"
        results = run_bending_analysis(output_dir=output_dir)
        print("分析结果:", results)
    except Exception as e:
        print(f"运行失败: {e}")
