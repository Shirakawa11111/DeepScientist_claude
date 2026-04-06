"""
石墨烯圆柱形弯曲分析模块
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.optimize import curve_fit
import os
from typing import Tuple, Optional


class CylindricalBendingAnalyzer:
    """圆柱形弯曲测试数据分析器"""

    def __init__(self, output_dir: str = "/home/rc/BO/20250612-2/src/results/output/"):
        self.output_dir = output_dir
        self.data_file = os.path.join(output_dir, "cylindrical_bending_data.txt")
        
    def load_data(self) -> pd.DataFrame:
        """加载圆柱形弯曲数据"""
        if not os.path.exists(self.data_file):
            raise FileNotFoundError(f"数据文件不存在: {self.data_file}")
            
        # 读取数据，跳过注释行
        data = pd.read_csv(
            self.data_file, 
            sep=r'\s+', 
            comment='#',
            names=['Curvature', 'Radius', 'Energy', 'EnergyPerAtom', 'Lx', 'Stress_xx', 'Stress_yy', 'Stress_zz']
        )
        
        # 计算弯曲能（相对于平面状态）
        E0 = data['Energy'].iloc[0]  # 平面状态能量
        
        # 重要修正：寻找能量最低点作为参考
        E_min = data['Energy'].min()
        if E_min < E0:
            print(f"\n警告: 发现更低能量状态 ({E_min:.4f} eV < {E0:.4f} eV)")
            print("使用最低能量状态作为参考点")
            E_ref = E_min
        else:
            E_ref = E0
            
        data['BendingEnergy'] = data['Energy'] - E_ref
        data['BendingEnergyPerAtom'] = data['EnergyPerAtom'] - (E_ref / len(data) * 3564)  # 假设3564个原子
        
        # 分析数据质量
        print(f"过滤前数据点数: {len(data)}")
        print(f"初始能量: {E0:.4f} eV")
        print(f"最小能量: {data['Energy'].min():.4f} eV")
        print(f"最大能量: {data['Energy'].max():.4f} eV")
        
        # 显示弯曲能分布
        print("\n弯曲能分布:")
        positive_count = 0
        for idx, row in data.iterrows():
            if idx < 10 or row['BendingEnergy'] < 0:
                print(f"  曲率 {row['Curvature']:.4f}: 弯曲能 {row['BendingEnergy']:.4f} eV")
            if row['BendingEnergy'] > 0:
                positive_count += 1
        
        print(f"\n警告: 大部分数据点({len(data)-positive_count}/{len(data)})显示能量降低!")
        print("这表明模拟可能存在问题。将使用能量绝对值进行拟合。")
        
        # 使用能量变化的绝对值
        data['BendingEnergyAbs'] = data['BendingEnergy'].abs()
        
        # 只保留有意义的数据点（排除初始点）
        data = data[data['Curvature'] > 0]
        
        # 过滤异常点：使用IQR方法
        Q1 = data['BendingEnergyAbs'].quantile(0.25)
        Q3 = data['BendingEnergyAbs'].quantile(0.75)
        IQR = Q3 - Q1
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR
        
        print(f"\n异常点检测 (IQR方法):")
        print(f"  Q1: {Q1:.4f} eV, Q3: {Q3:.4f} eV")
        print(f"  正常范围: [{max(0, lower_bound):.4f}, {upper_bound:.4f}] eV")
        
        # 标记异常点
        data['is_outlier'] = (data['BendingEnergyAbs'] < lower_bound) | (data['BendingEnergyAbs'] > upper_bound)
        outliers = data[data['is_outlier']]
        if len(outliers) > 0:
            print(f"  发现 {len(outliers)} 个异常点:")
            for idx, row in outliers.iterrows():
                print(f"    曲率 {row['Curvature']:.4f}: |弯曲能| = {row['BendingEnergyAbs']:.4f} eV")
        
        # 移除异常点
        data_clean = data[~data['is_outlier']].copy()
        print(f"\n过滤后数据点数: {len(data_clean)} (移除了 {len(data) - len(data_clean)} 个异常点)")
        
        return data_clean
    
    def calculate_bending_rigidity(
        self, 
        data: pd.DataFrame, 
        max_curvature_fit: float = 0.005,
        system_length: float = 145.81804,  # Lx from data file
        system_width: float = 93.359033,    # Ly from data file
    ) -> Tuple[float, float, dict]:
        """
        计算弯曲刚度
        
        参数:
            data: 数据DataFrame
            max_curvature_fit: 用于拟合的最大曲率
            system_length: 系统x方向长度 (Å)
            system_width: 系统y方向宽度 (Å)
            
        返回:
            D_2D: 2D弯曲刚度 (eV)
            D_3D: 3D弯曲刚度 (eV·Å)
            fit_info: 拟合信息字典
        """
        # 选择线性区域数据进行拟合
        fit_data = data[data['Curvature'] <= max_curvature_fit]
        fit_data = fit_data[fit_data['Curvature'] > 0]  # 排除平面状态
        
        if len(fit_data) < 3:
            raise ValueError("拟合数据点不足")
        
        # 弯曲能密度 = 弯曲能 / 面积
        system_area = system_length * system_width
        # 使用能量绝对值进行拟合
        fit_data['EnergyDensity'] = fit_data['BendingEnergyAbs'] / system_area
        
        # 根据连续介质理论：U = (1/2) * D * κ²
        # 其中 U 是单位面积的弯曲能，D 是弯曲刚度，κ 是曲率
        curvature_squared = fit_data['Curvature'] ** 2
        energy_density = fit_data['EnergyDensity']
        
        # 线性拟合
        def linear_func(x, a):
            return a * x
        
        # 使用加权最小二乘法，给小曲率数据更高权重
        weights = 1.0 / (1.0 + 100 * curvature_squared)  # 权重随曲率平方减小
        
        try:
            popt, pcov = curve_fit(linear_func, curvature_squared, energy_density, sigma=1/weights)
            D_2D = 2 * popt[0]  # 从斜率提取弯曲刚度
        except:
            # 如果加权拟合失败，使用普通拟合
            popt, pcov = curve_fit(linear_func, curvature_squared, energy_density)
            D_2D = 2 * popt[0]
        
        # 计算拟合误差
        perr = np.sqrt(np.diag(pcov))
        D_2D_error = 2 * perr[0]
        
        # 计算R²值
        residuals = energy_density - linear_func(curvature_squared, *popt)
        ss_res = np.sum(residuals**2)
        ss_tot = np.sum((energy_density - np.mean(energy_density))**2)
        r_squared = 1 - (ss_res / ss_tot)
        
        # 3D弯曲刚度（假设石墨烯厚度）
        thickness = 3.35  # Å
        D_3D = D_2D / thickness
        
        fit_info = {
            'slope': popt[0],
            'slope_error': perr[0],
            'r_squared': r_squared,
            'n_points': len(fit_data),
            'max_curvature_used': fit_data['Curvature'].max(),
            'thickness': thickness,
            'system_area': system_area
        }
        
        return D_2D, D_3D, fit_info
    
    def plot_results(
        self, 
        data: pd.DataFrame,
        D_2D: float,
        fit_info: dict,
        save_path: Optional[str] = None
    ) -> None:
        """生成分析图表"""
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        
        # 1. 能量 vs 曲率
        ax1 = axes[0, 0]
        # 显示原始数据（包括正负值）
        ax1.plot(data['Curvature'] * 1000, data['BendingEnergyPerAtom'] * 1000, 'o-', markersize=6, label='Data')
        # 标记异常点（如果有）
        if 'is_outlier' in data.columns:
            outliers = data[data['is_outlier']]
            if len(outliers) > 0:
                ax1.plot(outliers['Curvature'] * 1000, outliers['BendingEnergyPerAtom'] * 1000, 
                        'rx', markersize=8, label='Outliers')
        ax1.axhline(y=0, color='k', linestyle='--', alpha=0.3)
        ax1.set_xlabel('Curvature (1/nm)')
        ax1.set_ylabel('Bending Energy per Atom (meV)')
        ax1.set_title('Bending Energy vs Curvature')
        ax1.grid(True, alpha=0.3)
        ax1.legend()
        
        # 2. 能量密度 vs 曲率平方（带拟合）
        ax2 = axes[0, 1]
        system_area = fit_info['system_area']
        # 使用能量绝对值
        energy_density = data['BendingEnergyAbs'] / system_area
        curvature_squared = data['Curvature'] ** 2
        
        # 绘制所有数据点
        ax2.plot(curvature_squared * 1e6, energy_density, 'o', label='Data', markersize=6)
        
        # 绘制拟合线
        max_k2_fit = fit_info['max_curvature_used'] ** 2
        k2_fit = np.linspace(0, max_k2_fit * 1.2, 100)
        u_fit = 0.5 * D_2D * k2_fit
        ax2.plot(k2_fit * 1e6, u_fit, 'r--', linewidth=2, 
                label=f'Fit: D = {D_2D:.3f} eV\n$R^2$ = {fit_info["r_squared"]:.4f}')
        
        ax2.set_xlabel('Curvature Squared (×10⁻⁶ 1/Å²)')
        ax2.set_ylabel('|Energy Density| (eV/Å²)')
        ax2.set_title('Absolute Energy Density vs Curvature Squared')
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        
        # 3. 应力分量 vs 曲率
        ax3 = axes[1, 0]
        ax3.plot(data['Curvature'] * 1000, data['Stress_xx'], 'o-', label='σ_xx', markersize=6)
        ax3.plot(data['Curvature'] * 1000, data['Stress_yy'], 's-', label='σ_yy', markersize=6)
        ax3.plot(data['Curvature'] * 1000, data['Stress_zz'], '^-', label='σ_zz', markersize=6)
        ax3.set_xlabel('Curvature (1/nm)')
        ax3.set_ylabel('Stress (GPa)')
        ax3.set_title('Stress Components vs Curvature')
        ax3.legend()
        ax3.grid(True, alpha=0.3)
        ax3.axhline(y=0, color='k', linestyle=':', alpha=0.5)
        
        # 4. 半径 vs 能量
        ax4 = axes[1, 1]
        # 排除无穷大半径（平面状态）
        radius_data = data[data['Radius'] != np.inf]
        if len(radius_data) > 0:
            ax4.plot(radius_data['Radius'], radius_data['BendingEnergyPerAtom'] * 1000, 'o-', markersize=6)
            ax4.set_xlabel('Radius (Å)')
            ax4.set_ylabel('Bending Energy per Atom (meV)')
            ax4.set_title('Bending Energy vs Radius')
            ax4.grid(True, alpha=0.3)
            ax4.set_xscale('log')
        
        plt.tight_layout()
        
        if save_path is None:
            save_path = os.path.join(self.output_dir, "cylindrical_bending_analysis.png")
        
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"分析图表已保存: {save_path}")
        plt.close()
        
    def analyze(
        self, 
        max_curvature_fit: float = 0.005,
        plot: bool = True
    ) -> dict:
        """执行完整的圆柱形弯曲分析"""
        try:
            print("开始圆柱形弯曲分析...")
            
            # 1. 加载数据
            data = self.load_data()
            print(f"成功加载 {len(data)} 个数据点")
            
            # 2. 计算弯曲刚度
            D_2D, D_3D, fit_info = self.calculate_bending_rigidity(data, max_curvature_fit)
            
            # 3. 生成图表
            if plot:
                self.plot_results(data, D_2D, fit_info)
            
            # 4. 计算弯曲模量（使用梁理论关系）
            # 对于各向同性材料：D = E * h³ / (12 * (1 - ν²))
            # 对于石墨烯，通常假设 ν ≈ 0.16
            poisson_ratio = 0.16
            thickness = fit_info['thickness']
            E_bending = 12 * D_3D * (1 - poisson_ratio**2) / (thickness**2)
            
            # 添加参考值比较
            # 石墨烯的典型弯曲刚度约为 1-2 eV
            if D_2D < 0.5 or D_2D > 5.0:
                print(f"\n注意: 计算的弯曲刚度 ({D_2D:.2f} eV) 偏离典型值范围 (1-2 eV)")
                print(f"      这可能表明模拟存在问题。")
            
            # 5. 编译结果
            results = {
                'bending_rigidity_2D': D_2D,
                'bending_rigidity_2D_error': fit_info['slope_error'] * 2,
                'bending_rigidity_3D': D_3D,
                'bending_modulus': E_bending,
                'fit_r_squared': fit_info['r_squared'],
                'fit_n_points': fit_info['n_points'],
                'max_curvature': data['Curvature'].max(),
                'max_bending_energy_per_atom': data['BendingEnergyPerAtom'].max(),
                'thickness': thickness,
                'system_area': fit_info['system_area']
            }
            
            print(f"\n圆柱形弯曲分析结果:")
            print(f"  2D弯曲刚度 (D₂D): {D_2D:.4f} ± {results['bending_rigidity_2D_error']:.4f} eV")
            print(f"  3D弯曲刚度 (D₃D): {D_3D:.4f} eV·Å")
            print(f"  弯曲模量 (E_bending): {E_bending:.2f} GPa")
            print(f"  拟合质量:")
            print(f"    R²: {fit_info['r_squared']:.4f}")
            print(f"    数据点数: {fit_info['n_points']}")
            print(f"    最大拟合曲率: {fit_info['max_curvature_used']:.4f} 1/Å")
            
            # 检查是否大部分数据显示能量降低
            negative_energy_count = len(data[data['BendingEnergy'] < 0])
            if negative_energy_count > len(data) * 0.5:
                print(f"\n⚠️  警告: {negative_energy_count}/{len(data)} 个数据点显示能量降低!")
                print(f"   以上结果基于能量绝对值计算。")
                print(f"   可能原因:")
                print(f"   1. 初始结构未充分优化")
                print(f"   2. 周期性边界条件导致的伪影")
                print(f"   3. 弯曲变形方法不当")
                print(f"   建议重新运行模拟，确保初始结构充分松弛。")
            
            return results
            
        except Exception as e:
            print(f"圆柱形弯曲分析失败: {e}")
            raise


def run_cylindrical_bending_analysis(output_dir: str = "/home/rc/BO/20250612-2/src/results/output/", **kwargs) -> dict:
    """便利函数：运行圆柱形弯曲分析"""
    analyzer = CylindricalBendingAnalyzer(output_dir)
    return analyzer.analyze(**kwargs)


if __name__ == "__main__":
    # 独立运行测试
    try:
        # 尝试不同的拟合范围
        print("\n--- 使用较小曲率范围 (max_curvature_fit=0.002) ---")
        results = run_cylindrical_bending_analysis(max_curvature_fit=0.002)
        print("\n完整结果:", results)
    except Exception as e:
        print(f"运行失败: {e}")