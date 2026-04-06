"""
纳米压痕测试分析模块
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.optimize import curve_fit
import os

class NanoindentationAnalyzer:
    """纳米压痕数据分析器"""
    
    def __init__(self, output_dir: str = "/home/rc/BO/20250612-2/src/results/output/"):
        self.output_dir = output_dir
        self.data_file = os.path.join(output_dir, "nanoindentation_data.txt")
        
    def load_data(self) -> pd.DataFrame:
        """加载纳米压痕数据"""
        if not os.path.exists(self.data_file):
            raise FileNotFoundError(f"数据文件不存在: {self.data_file}")
            
        # 读取数据
        data = pd.read_csv(
            self.data_file,
            sep=r'\s+',
            comment='#',
            names=['Depth', 'Force', 'Energy', 'Contact_atoms', 'Max_stress']
        )
        
        # 移除零深度点
        data = data[data['Depth'] > 0].copy()
        
        return data
    
    def analyze_mechanical_properties(self, data: pd.DataFrame, R_tip: float = 20.0) -> dict:
        """
        分析力学性质
        
        对于球形压头的赫兹接触:
        F = (4/3) * E_eff * R^(1/2) * δ^(3/2)
        
        其中:
        - F: 压痕力
        - E_eff: 有效杨氏模量
        - R: 压头半径
        - δ: 压入深度
        """
        # 首先找到接触点（力开始非零的位置）
        contact_start = data[data['Force'] > 0.01]['Depth'].min() if len(data[data['Force'] > 0.01]) > 0 else 0
        print(f"检测到接触开始深度: {contact_start:.2f} Å")
        
        # 只分析接触后的数据
        contact_data = data[data['Depth'] >= contact_start].copy()
        contact_data['Adjusted_Depth'] = contact_data['Depth'] - contact_start
        
        # 选择弹性区域（接触后的初始线性部分）
        linear_cutoff = 0.3 * contact_data['Adjusted_Depth'].max()
        linear_data = contact_data[contact_data['Adjusted_Depth'] <= linear_cutoff].copy()
        linear_data = linear_data[linear_data['Force'] > 0].copy()  # 确保力为正
        
        if len(linear_data) < 5:
            raise ValueError("线性区域数据点不足")
        
        # 赫兹模型拟合
        def hertz_model(depth, E_eff):
            return (4/3) * E_eff * np.sqrt(R_tip) * depth**1.5
        
        # 拟合（使用调整后的深度）
        popt, pcov = curve_fit(
            hertz_model,
            linear_data['Adjusted_Depth'],
            linear_data['Force'],
            p0=[100.0]  # 初始猜测 E_eff
        )
        
        E_eff = popt[0]
        
        # 计算R²
        residuals = linear_data['Force'] - hertz_model(linear_data['Adjusted_Depth'], E_eff)
        ss_res = np.sum(residuals**2)
        ss_tot = np.sum((linear_data['Force'] - np.mean(linear_data['Force']))**2)
        r_squared = 1 - (ss_res / ss_tot) if ss_tot > 0 else 0
        
        # 对于石墨烯，假设泊松比 ν = 0.16
        poisson_ratio = 0.16
        # 从有效模量计算杨氏模量
        # 1/E_eff = (1-ν²)/E
        E_young = E_eff * (1 - poisson_ratio**2)
        
        # 计算2D模量（乘以厚度）
        thickness = 3.35  # Å
        E_2D = E_young * thickness
        
        # 从压痕测试估算弯曲刚度
        # 使用板理论关系: D = E*h³/(12(1-ν²))
        D_estimated = E_young * thickness**3 / (12 * (1 - poisson_ratio**2))
        
        # 计算最大力和对应深度
        max_force_idx = data['Force'].idxmax()
        max_force = data['Force'].max()
        max_force_depth = data.loc[max_force_idx, 'Depth']
        
        results = {
            'effective_modulus': E_eff,
            'youngs_modulus': E_young,
            'youngs_modulus_GPa': E_young * 160.2,  # eV/Å³ to GPa
            'E_2D': E_2D,
            'E_2D_GPa_nm': E_2D * 16.02,  # eV/Å² to GPa·nm
            'bending_rigidity_estimated': D_estimated,
            'fit_r_squared': r_squared,
            'linear_points': len(linear_data),
            'max_force': max_force,
            'max_force_depth': max_force_depth,
            'tip_radius': R_tip
        }
        
        return results
    
    def plot_results(self, data: pd.DataFrame, results: dict, save_path: str = None):
        """生成分析图表"""
        fig, axes = plt.subplots(2, 2, figsize=(12, 10))
        
        # 1. 力-位移曲线
        ax1 = axes[0, 0]
        ax1.plot(data['Depth'], data['Force'], 'o-', markersize=4)
        
        # 添加赫兹拟合
        linear_cutoff = 0.3 * data['Depth'].max()
        depth_fit = np.linspace(0, linear_cutoff, 100)
        force_fit = (4/3) * results['effective_modulus'] * np.sqrt(results['tip_radius']) * depth_fit**1.5
        ax1.plot(depth_fit, force_fit, 'r--', linewidth=2, 
                label=f'Hertz fit: E_eff = {results["effective_modulus"]:.1f} eV/Å³')
        
        ax1.set_xlabel('Indentation Depth (Å)')
        ax1.set_ylabel('Force (eV/Å)')
        ax1.set_title('Force-Displacement Curve')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # 2. 应力分布
        ax2 = axes[0, 1]
        ax2.plot(data['Depth'], data['Max_stress'], 'o-', markersize=4)
        ax2.set_xlabel('Indentation Depth (Å)')
        ax2.set_ylabel('Maximum Stress (GPa)')
        ax2.set_title('Maximum Stress vs Depth')
        ax2.grid(True, alpha=0.3)
        
        # 3. 接触原子数
        ax3 = axes[1, 0]
        ax3.plot(data['Depth'], data['Contact_atoms'], 'o-', markersize=4)
        ax3.set_xlabel('Indentation Depth (Å)')
        ax3.set_ylabel('Number of Contact Atoms')
        ax3.set_title('Contact Area Evolution')
        ax3.grid(True, alpha=0.3)
        
        # 4. 结果总结
        ax4 = axes[1, 1]
        y_pos = 0.9
        results_text = [
            f'Effective Modulus: {results["effective_modulus"]:.2f} eV/Å³',
            f'Young\'s Modulus: {results["youngs_modulus_GPa"]:.1f} GPa',
            f'2D Modulus: {results["E_2D_GPa_nm"]:.1f} GPa·nm',
            f'Est. Bending Rigidity: {results["bending_rigidity_estimated"]:.2f} eV',
            f'',
            f'Fit Quality:',
            f'  R² = {results["fit_r_squared"]:.4f}',
            f'  Linear points: {results["linear_points"]}',
            f'',
            f'Max Force: {results["max_force"]:.2f} eV/Å',
            f'at depth: {results["max_force_depth"]:.2f} Å'
        ]
        
        for text in results_text:
            ax4.text(0.1, y_pos, text, transform=ax4.transAxes, fontsize=10)
            y_pos -= 0.08
            
        ax4.set_xlim(0, 1)
        ax4.set_ylim(0, 1)
        ax4.axis('off')
        ax4.set_title('Analysis Results')
        
        plt.tight_layout()
        
        if save_path is None:
            save_path = os.path.join(self.output_dir, "nanoindentation_analysis.png")
        
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"分析图表已保存: {save_path}")
        plt.close()
        
    def analyze(self, R_tip: float = 20.0, plot: bool = True) -> dict:
        """执行完整的纳米压痕分析"""
        try:
            print("开始纳米压痕分析...")
            
            # 1. 加载数据
            data = self.load_data()
            print(f"成功加载 {len(data)} 个数据点")
            
            # 2. 分析力学性质
            results = self.analyze_mechanical_properties(data, R_tip)
            
            # 3. 生成图表
            if plot:
                self.plot_results(data, results)
            
            # 4. 输出结果
            print(f"\n纳米压痕分析结果:")
            print(f"  有效模量: {results['effective_modulus']:.2f} eV/Å³")
            print(f"  杨氏模量: {results['youngs_modulus_GPa']:.1f} GPa")
            print(f"  2D模量: {results['E_2D_GPa_nm']:.1f} GPa·nm")
            print(f"  估算弯曲刚度: {results['bending_rigidity_estimated']:.2f} eV")
            print(f"  拟合质量:")
            print(f"    R²: {results['fit_r_squared']:.4f}")
            print(f"    线性区数据点: {results['linear_points']}")
            print(f"  最大力: {results['max_force']:.2f} eV/Å (深度: {results['max_force_depth']:.2f} Å)")
            
            # 与其他方法比较
            print(f"\n与其他测试方法比较:")
            print(f"  悬臂梁测试: D = 703 eV")
            print(f"  圆柱弯曲测试: D = 218 eV (基于能量绝对值)")
            print(f"  纳米压痕估算: D = {results['bending_rigidity_estimated']:.1f} eV")
            print(f"  文献参考值: D = 1-2 eV")
            
            return results
            
        except Exception as e:
            print(f"纳米压痕分析失败: {e}")
            raise

def run_nanoindentation_analysis(**kwargs):
    """便利函数：运行纳米压痕分析"""
    analyzer = NanoindentationAnalyzer()
    return analyzer.analyze(**kwargs)

if __name__ == "__main__":
    # 独立运行测试
    try:
        results = run_nanoindentation_analysis()
        print("\n分析完成!")
    except Exception as e:
        print(f"运行失败: {e}")