import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os
from typing import List, Tuple, Optional


def _trapezoid_area(y, x) -> float:
    """NumPy 2.x compatibility wrapper for trapezoidal integration."""
    if hasattr(np, "trapezoid"):
        return float(np.trapezoid(y, x))
    return float(np.trapz(y, x))

class TensileAnalyzer:
    """石墨烯拉伸测试分析器 (最终修正版)
    
    韧性计算说明：
    - 计算从应变为0到最高应力点之间的应力-应变曲线下面积
    - 这代表材料在断裂前吸收的能量（真正的断裂韧性）
    - 不包括断裂后的塑性变形部分
    """

    def __init__(self, output_dir: str = "./output"):
        self.output_dir = output_dir
        # 注意：不再需要 thickness，因为应力单位已在LAMMPS中处理好

    def extract_lammps_data(self, input_file: str) -> pd.DataFrame:
        """
        从LAMMPS日志文件中直接读取应力和应变数据。
        通过动态查找列名来提取数据，使其更加稳健。
        """
        if not os.path.exists(input_file):
            raise FileNotFoundError(f"输入文件不存在: {input_file}")

        try:
            with open(input_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
        except UnicodeDecodeError:
            try:
                # 如果UTF-8解码失败，尝试使用latin-1编码
                with open(input_file, 'r', encoding='latin-1') as f:
                    lines = f.readlines()
            except UnicodeDecodeError:
                # 如果仍然失败，可能是gzip压缩文件
                import gzip
                try:
                    with gzip.open(input_file, 'rt', encoding='utf-8') as f:
                        lines = f.readlines()
                except:
                    # 最后尝试以二进制模式读取并转换
                    with open(input_file, 'rb') as f:
                        content = f.read()
                        # 尝试解码为文本
                        text = content.decode('utf-8', errors='ignore')
                        lines = text.splitlines(True)

        # Step 1: 找到包含v_strain的表头行
        header_line = None
        start_row = None
        for i, line in enumerate(lines):
            # 寻找包含 "Step" 和 "v_strain" 的行作为表头
            if line.strip().startswith("Step") and "v_strain" in line:
                header_line = line.strip().split()
                start_row = i
                break
        
        if start_row is None or header_line is None:
            raise ValueError("未在日志文件中找到'Step'表头行")

        # Step 2: 动态确定所需列的索引
        print(f"表头列: {header_line}")
        print(f"查找的列名: Step, v_strain, v_stress_xx")
        try:
            # 这些名字必须与 LAMMPS thermo_style 中的变量名完全一致
            step_idx = header_line.index("Step")
            strain_idx = header_line.index("v_strain")
            stress_idx = header_line.index("v_stress_xx") # 对应 LAMMPS 里的 v_stress_xx
        except ValueError as e:
            # 打印更详细的调试信息
            print(f"表头列: {header_line}")
            print(f"查找的列名: Step, v_strain, v_stress_xx")
            raise ValueError(f"表头中缺少必要的列: {e}")

        # Step 3: 逐行解析数据区
        data = []
        # 从表头的下一行开始解析
        for line in lines[start_row + 1:]:
            parts = line.strip().split()
            # 确保行是有效的数据行（有足够多的列，且Step列是数字）
            if len(parts) > max(step_idx, strain_idx, stress_idx) and parts[step_idx].replace('.', '', 1).replace('-', '', 1).isdigit():
                try:
                    step = int(parts[step_idx])
                    strain = float(parts[strain_idx])
                    stress = float(parts[stress_idx]) # 单位已经是 GPa
                    data.append({'Step': step, 'Strain': strain, 'Stress_GPa': stress})
                except (ValueError, IndexError):
                    # 如果某一行格式不正确，跳过它
                    continue
            else:
                # 遇到非数据行（如 "Loop time of ..." 或 "ERROR: Lost atoms"），说明数据部分结束
                break

        df = pd.DataFrame(data)
        if df.empty:
            raise ValueError("未能从日志文件中提取到任何有效数据")
        return df

    def calculate_mechanical_properties(self, df: pd.DataFrame) -> tuple[float, float, float]:
        """计算杨氏模量、断裂强度和韧性"""
        if df.empty or 'Strain' not in df.columns or 'Stress_GPa' not in df.columns:
            raise ValueError("数据不完整，无法计算力学性质")

        # 找到断裂强度 (应力的最大值)
        fracture_strength = float(df['Stress_GPa'].max())
        
        # 找到达到最大应力时的应变
        max_stress_idx = df['Stress_GPa'].idxmax()
        max_stress_strain = float(df.loc[max_stress_idx, 'Strain'])

        # 计算杨氏模量（弹性区间：应变 0 < strain <= 0.02）
        elastic_df = df[(df['Strain'] > 0) & (df['Strain'] <= 0.02)]
        if len(elastic_df) < 2:
            print("警告: 弹性区间 (strain <= 0.02) 数据点不足，无法计算杨氏模量。返回 0。")
            youngs_modulus = 0.0
        else:
            coeffs = np.polyfit(elastic_df['Strain'], elastic_df['Stress_GPa'], 1)
            youngs_modulus = float(coeffs[0])  # GPa

        # 计算韧性（从开始到最高应力点的应力-应变曲线下面积）
        # 确保应变是单调递增的，并去除重复值
        df_sorted = df.sort_values(by='Strain').drop_duplicates(subset='Strain')
        
        # 只取从开始到最高应力点的数据
        df_to_peak = df_sorted[df_sorted['Strain'] <= max_stress_strain]
        
        if len(df_to_peak) < 2:
            print("警告: 到达最高应力点之前的数据点不足，使用全部数据计算韧性。")
            toughness = _trapezoid_area(df_sorted['Stress_GPa'], df_sorted['Strain'])
        else:
            # 计算从开始到最高点的面积（真正的断裂韧性）
            toughness = _trapezoid_area(df_to_peak['Stress_GPa'], df_to_peak['Strain'])

        return youngs_modulus, fracture_strength, toughness

    def create_stress_strain_plot(self, df: pd.DataFrame, save_path: Optional[str] = None):
        """生成应力-应变曲线图"""
        plt.style.use('seaborn-v0_8-whitegrid') # 使用更美观的绘图风格
        plt.figure(figsize=(10, 6))
        
        plt.plot(df['Strain'], df['Stress_GPa'], label="Graphene", color="r", linewidth=2)
        
        plt.xlabel("Strain", fontsize=14)
        plt.ylabel("Stress (GPa)", fontsize=14)
        plt.title("Stress-Strain Curve for Graphene", fontsize=16)
        plt.legend(fontsize=12)
        plt.tick_params(axis='both', which='major', labelsize=12)
        
        # 标注杨氏模量和断裂强度
        props_text = []
        youngs_modulus, fracture_strength, toughness = self.calculate_mechanical_properties(df)
        if youngs_modulus > 0:
            props_text.append(f"Young's Modulus: {youngs_modulus:.2f} GPa")
        props_text.append(f"Fracture Strength: {fracture_strength:.2f} GPa")
        
        plt.text(0.05, 0.95, "\n".join(props_text), transform=plt.gca().transAxes,
                 fontsize=12, verticalalignment='top', bbox=dict(boxstyle='round,pad=0.5', fc='wheat', alpha=0.5))

        if save_path is None:
            save_path = os.path.join(self.output_dir, "stress_strain_curve.png")
        plt.savefig(save_path, dpi=300, bbox_inches="tight")
        print(f"应力-应变曲线已保存: {save_path}")
        plt.close()

    def analyze(self) -> dict:
        """执行完整的拉伸分析流程"""
        try:
            # <<< MODIFIED: 确保文件名与LAMMPS脚本中的log命令一致
            tensile_log_file = os.path.join(self.output_dir, "graphene_tensile_stress_strain.log")
            
            print("开始拉伸分析...")
            print(f"读取日志文件: {tensile_log_file}")
            df = self.extract_lammps_data(tensile_log_file)
            print(f"成功提取 {len(df)} 个数据点")

            youngs_modulus, fracture_strength, toughness = self.calculate_mechanical_properties(df)
            self.create_stress_strain_plot(df)

            results = {
                "youngs_modulus_gpa": youngs_modulus,
                "fracture_strength_gpa": fracture_strength,
                "toughness_gj_per_m3": toughness,
                "max_strain": df['Strain'].max(),
                "data_points": len(df)
            }

            print("\n--- 拉伸分析完成 ---")
            print(f"  杨氏模量 (Young's Modulus): {youngs_modulus:.2f} GPa")
            print(f"  断裂强度 (Fracture Strength): {fracture_strength:.2f} GPa")
            print(f"  断裂韧性 (Toughness): {toughness:.4f} GJ/m³") # 从开始到最高应力点的曲线下面积
            print(f"  断裂应变 (Fracture Strain): {df['Strain'].max():.4f}")
            
            return results
        except Exception as e:
            print(f"拉伸分析失败: {e}")
            raise

def run_tensile_analysis(output_dir: str = "./output") -> dict:
    """便利函数：运行拉伸分析"""
    analyzer = TensileAnalyzer(output_dir)
    return analyzer.analyze()

if __name__ == "__main__":
    print("--- Inside the '__main__' block ---")
    # 独立运行测试
    try:
        # 确保输出目录存在
        if not os.path.exists("./output"):
            os.makedirs("./output")
        results = run_tensile_analysis()
        print("\n分析结果字典:", results)
    except Exception as e:
        print(f"\n主程序运行失败: {e}")
