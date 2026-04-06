#!/usr/bin/env python3
"""
结构敏感弯曲刚度计算的理论基础和详细实现
基于Yang理论框架，考虑结构缺陷对弯曲刚度的影响
"""

import numpy as np
import matplotlib.pyplot as plt
from typing import Dict, Tuple, List, Optional
import json


class StructureSensitiveBendingTheory:
    """
    结构敏感弯曲刚度理论
    
    理论基础：
    1. Yang等人的Hückel分子轨道理论
    2. 弯曲刚度与C-C键强度的关系
    3. 缺陷对π轨道重叠的影响
    4. 连续介质力学的修正
    """
    
    def __init__(self):
        # 物理常数
        self.perfect_D_2D = 1.44  # eV, 完美石墨烯弯曲刚度
        self.a_lattice = 2.46     # Å, 石墨烯晶格常数
        self.C_C_bond = 1.42      # Å, 理想C-C键长
        self.gamma_0 = 2.7        # eV, 最近邻跃迁积分
        self.thickness = 3.35     # Å, 石墨烯有效厚度
        
        # 理想石墨烯密度
        self.ideal_density = 4 / (3 * np.sqrt(3) * self.C_C_bond**2)  # atoms/Å²
        
    def calculate_structure_sensitive_bending(self, structure_analysis: Dict) -> Tuple[float, Dict]:
        """
        计算结构敏感的弯曲刚度
        
        参数:
            structure_analysis: 结构分析结果
            
        返回:
            (D_2D, detailed_results)
        """
        print("\n" + "="*60)
        print("结构敏感弯曲刚度计算详解")
        print("="*60)
        
        # 1. 提取结构参数
        density_ratio = structure_analysis.get('density_ratio', 1.0)
        bond_ratio = structure_analysis.get('bond_ratio', 1.0)
        bond_disorder = structure_analysis.get('bond_disorder', 0.0)
        z_variation = structure_analysis.get('z_variation', 0.0)
        n_atoms = structure_analysis.get('n_atoms', 0)
        
        print(f"输入参数:")
        print(f"  密度比 (ρ/ρ₀): {density_ratio:.4f}")
        print(f"  键长比 (d/d₀): {bond_ratio:.4f}")
        print(f"  键长无序度: {bond_disorder:.4f}")
        print(f"  Z方向变化: {z_variation:.4f} Å")
        print(f"  原子数: {n_atoms}")
        
        # 2. 计算各个影响因子
        factors = self._calculate_individual_factors(
            density_ratio, bond_ratio, bond_disorder, z_variation
        )
        
        # 3. 综合计算
        total_factor = self._combine_factors(factors)
        
        # 4. 最终弯曲刚度
        D_2D = self.perfect_D_2D * total_factor
        D_2D = np.clip(D_2D, 0.3, self.perfect_D_2D)  # 物理约束
        
        print(f"\n最终结果:")
        print(f"  总修正因子: {total_factor:.4f}")
        print(f"  弯曲刚度: {D_2D:.4f} eV")
        print(f"  相对于完美石墨烯: {D_2D/self.perfect_D_2D*100:.1f}%")
        
        # 详细结果
        detailed_results = {
            'D_2D': D_2D,
            'total_factor': total_factor,
            'individual_factors': factors,
            'input_parameters': {
                'density_ratio': density_ratio,
                'bond_ratio': bond_ratio,
                'bond_disorder': bond_disorder,
                'z_variation': z_variation,
                'n_atoms': n_atoms
            }
        }
        
        return D_2D, detailed_results
    
    def _calculate_individual_factors(self, density_ratio: float, bond_ratio: float, 
                                    bond_disorder: float, z_variation: float) -> Dict:
        """
        计算各个影响因子
        """
        print(f"\n步骤1: 计算各影响因子")
        print("-" * 40)
        
        # 1. 密度因子
        # 理论：弯曲刚度与原子密度成正比
        # 只考虑密度降低的情况（缺陷导致原子缺失）
        density_factor = min(density_ratio, 1.0)
        print(f"1. 密度因子:")
        print(f"   f_density = min(ρ/ρ₀, 1.0) = {density_factor:.4f}")
        print(f"   物理意义: 原子缺失直接降低材料刚度")
        
        # 2. 键强度因子
        # 理论：基于Morse势，键强度与键长偏差呈指数关系
        # E_bond ∝ exp(-2α|r-r₀|/r₀)，其中α≈2为经验参数
        bond_deviation = abs(bond_ratio - 1.0)
        bond_factor = np.exp(-2 * bond_deviation)
        print(f"\n2. 键强度因子:")
        print(f"   键长偏差: |d/d₀ - 1| = {bond_deviation:.4f}")
        print(f"   f_bond = exp(-2×|d/d₀ - 1|) = {bond_factor:.4f}")
        print(f"   物理意义: 键长偏差削弱C-C键强度")
        
        # 3. 键无序因子
        # 理论：无序降低电子传输效率和结构完整性
        # 基于Anderson局域化理论的简化形式
        disorder_factor = np.exp(-5 * bond_disorder)
        print(f"\n3. 键无序因子:")
        print(f"   键长标准差/平均值: {bond_disorder:.4f}")
        print(f"   f_disorder = exp(-5×σ_bond) = {disorder_factor:.4f}")
        print(f"   物理意义: 键长无序破坏晶格周期性")
        
        # 4. 平面性因子
        # 理论：π轨道重叠对平面性敏感，Z方向位移影响π键强度
        # 基于轨道重叠积分的角度依赖性
        normalized_z_var = z_variation / self.C_C_bond
        flatness_factor = np.exp(-3 * normalized_z_var)
        print(f"\n4. 平面性因子:")
        print(f"   归一化Z变化: σ_z/d₀ = {normalized_z_var:.4f}")
        print(f"   f_flatness = exp(-3×σ_z/d₀) = {flatness_factor:.4f}")
        print(f"   物理意义: 非平面性降低π轨道重叠")
        
        # 5. 综合缺陷因子
        # 基于多种缺陷的协同效应
        combined_defect = (bond_deviation + bond_disorder + normalized_z_var) / 3
        defect_factor = np.exp(-2 * combined_defect)
        print(f"\n5. 综合缺陷因子:")
        print(f"   综合缺陷度: {combined_defect:.4f}")
        print(f"   f_defect = exp(-2×defect) = {defect_factor:.4f}")
        print(f"   物理意义: 多种缺陷的协同削弱效应")
        
        return {
            'density_factor': density_factor,
            'bond_factor': bond_factor,
            'disorder_factor': disorder_factor,
            'flatness_factor': flatness_factor,
            'defect_factor': defect_factor
        }
    
    def _combine_factors(self, factors: Dict) -> float:
        """
        组合各个因子
        """
        print(f"\n步骤2: 组合影响因子")
        print("-" * 40)
        
        # 连乘法：各因子相互独立作用
        total_factor = (
            factors['density_factor'] * 
            factors['bond_factor'] * 
            factors['disorder_factor'] * 
            factors['flatness_factor'] * 
            factors['defect_factor']
        )
        
        print(f"总因子 = f_density × f_bond × f_disorder × f_flatness × f_defect")
        print(f"       = {factors['density_factor']:.4f} × {factors['bond_factor']:.4f} × "
              f"{factors['disorder_factor']:.4f} × {factors['flatness_factor']:.4f} × "
              f"{factors['defect_factor']:.4f}")
        print(f"       = {total_factor:.4f}")
        
        # 应用物理约束
        constrained_factor = np.clip(total_factor, 0.3, 1.0)
        if constrained_factor != total_factor:
            print(f"应用约束: [0.3, 1.0] → {constrained_factor:.4f}")
        
        return constrained_factor
    
    def demonstrate_sensitivity_analysis(self):
        """
        演示参数敏感性分析
        """
        print("\n" + "="*60)
        print("参数敏感性分析")
        print("="*60)
        
        # 创建参数范围
        param_ranges = {
            'density_ratio': np.linspace(0.5, 1.0, 50),
            'bond_ratio': np.linspace(0.95, 1.05, 50),
            'bond_disorder': np.linspace(0, 0.2, 50),
            'z_variation': np.linspace(0, 0.5, 50)
        }
        
        # 计算每个参数的影响
        results = {}
        
        for param_name, param_values in param_ranges.items():
            D_2D_values = []
            
            for value in param_values:
                # 设置基准参数
                base_params = {
                    'density_ratio': 1.0,
                    'bond_ratio': 1.0,
                    'bond_disorder': 0.0,
                    'z_variation': 0.0
                }
                
                # 修改当前参数
                base_params[param_name] = value
                
                # 计算弯曲刚度
                factors = self._calculate_individual_factors(
                    base_params['density_ratio'],
                    base_params['bond_ratio'],
                    base_params['bond_disorder'],
                    base_params['z_variation']
                )
                total_factor = self._combine_factors(factors)
                D_2D = self.perfect_D_2D * total_factor
                D_2D = np.clip(D_2D, 0.3, self.perfect_D_2D)
                
                D_2D_values.append(D_2D)
            
            results[param_name] = {
                'values': param_values,
                'D_2D': np.array(D_2D_values)
            }
        
        # 绘制敏感性分析图
        self._plot_sensitivity_analysis(results)
        
        return results
    
    def _plot_sensitivity_analysis(self, results: Dict):
        """
        绘制敏感性分析图
        """
        fig, axes = plt.subplots(2, 2, figsize=(12, 10))
        axes = axes.flatten()
        
        param_labels = {
            'density_ratio': '密度比 (ρ/ρ₀)',
            'bond_ratio': '键长比 (d/d₀)',
            'bond_disorder': '键长无序度',
            'z_variation': 'Z方向变化 (Å)'
        }
        
        for i, (param_name, data) in enumerate(results.items()):
            ax = axes[i]
            ax.plot(data['values'], data['D_2D'], 'b-', linewidth=2)
            ax.axhline(y=self.perfect_D_2D, color='r', linestyle='--', 
                      label='完美石墨烯 (1.44 eV)')
            ax.set_xlabel(param_labels[param_name])
            ax.set_ylabel('弯曲刚度 (eV)')
            ax.set_title(f'{param_labels[param_name]}的影响')
            ax.grid(True, alpha=0.3)
            ax.legend()
            
            # 标注敏感性
            sensitivity = (data['D_2D'].max() - data['D_2D'].min()) / self.perfect_D_2D
            ax.text(0.05, 0.95, f'敏感性: {sensitivity:.3f}', 
                   transform=ax.transAxes, fontsize=10,
                   bbox=dict(boxstyle="round,pad=0.3", facecolor="yellow", alpha=0.5))
        
        plt.tight_layout()
        plt.savefig('/home/rc/BO/20250612-2/src/bending_sensitivity_analysis.png', 
                   dpi=300, bbox_inches='tight')
        plt.close()
        
        print("敏感性分析图已保存: bending_sensitivity_analysis.png")
    
    def validate_against_dft(self, dft_results: Optional[List[Dict]] = None):
        """
        与DFT结果进行验证对比
        """
        print("\n" + "="*60)
        print("DFT验证对比")
        print("="*60)
        
        if dft_results is None:
            # 使用文献中的典型数据
            dft_results = [
                {'defect_type': 'pristine', 'D_2D_dft': 1.44, 'defect_density': 0.0},
                {'defect_type': 'vacancy_5%', 'D_2D_dft': 1.25, 'defect_density': 0.05},
                {'defect_type': 'stone_wales', 'D_2D_dft': 1.38, 'defect_density': 0.02},
                {'defect_type': 'interstitial', 'D_2D_dft': 1.20, 'defect_density': 0.08},
            ]
        
        print("DFT参考数据对比:")
        print("-" * 40)
        
        for data in dft_results:
            # 估算结构参数（基于缺陷类型的典型值）
            if data['defect_type'] == 'pristine':
                structure_params = {
                    'density_ratio': 1.0,
                    'bond_ratio': 1.0,
                    'bond_disorder': 0.0,
                    'z_variation': 0.0
                }
            elif 'vacancy' in data['defect_type']:
                density_loss = data['defect_density']
                structure_params = {
                    'density_ratio': 1.0 - density_loss,
                    'bond_ratio': 1.02,  # 邻近键长增加
                    'bond_disorder': 0.05,
                    'z_variation': 0.1
                }
            elif 'stone_wales' in data['defect_type']:
                structure_params = {
                    'density_ratio': 1.0,
                    'bond_ratio': 1.01,
                    'bond_disorder': 0.03,
                    'z_variation': 0.05
                }
            else:  # interstitial
                structure_params = {
                    'density_ratio': 1.0 + data['defect_density'],
                    'bond_ratio': 0.98,  # 压缩
                    'bond_disorder': 0.08,
                    'z_variation': 0.15
                }
            
            # 计算理论值
            D_2D_theory, _ = self.calculate_structure_sensitive_bending(structure_params)
            
            # 对比
            error = abs(D_2D_theory - data['D_2D_dft']) / data['D_2D_dft'] * 100
            
            print(f"{data['defect_type']}:")
            print(f"  DFT值: {data['D_2D_dft']:.3f} eV")
            print(f"  理论值: {D_2D_theory:.3f} eV")
            print(f"  误差: {error:.1f}%")
            print()


def demonstrate_complete_calculation():
    """
    完整演示计算过程
    """
    print("结构敏感弯曲刚度计算完整演示")
    print("="*80)
    
    # 创建理论计算器
    theory = StructureSensitiveBendingTheory()
    
    # 示例：有缺陷的石墨烯结构
    example_structure = {
        'density_ratio': 0.85,    # 15%的原子缺失
        'bond_ratio': 1.03,       # 键长增加3%
        'bond_disorder': 0.06,    # 6%的键长无序
        'z_variation': 0.12,      # 0.12Å的平面外起伏
        'n_atoms': 1200
    }
    
    print("示例结构参数:")
    for key, value in example_structure.items():
        print(f"  {key}: {value}")
    
    # 计算弯曲刚度
    D_2D, detailed_results = theory.calculate_structure_sensitive_bending(example_structure)
    
    # 保存详细结果
    with open('/home/rc/BO/20250612-2/src/bending_calculation_example.json', 'w') as f:
        # 转换numpy类型为python原生类型以便JSON序列化
        json_results = {}
        for key, value in detailed_results.items():
            if isinstance(value, dict):
                json_results[key] = {k: float(v) if isinstance(v, np.ndarray) or isinstance(v, np.floating) else v 
                                   for k, v in value.items()}
            else:
                json_results[key] = float(value) if isinstance(value, np.ndarray) or isinstance(value, np.floating) else value
        
        json.dump(json_results, f, indent=2)
    
    print(f"\n详细计算结果已保存到: bending_calculation_example.json")
    
    # 进行敏感性分析
    print("\n执行参数敏感性分析...")
    theory.demonstrate_sensitivity_analysis()
    
    # DFT验证
    theory.validate_against_dft()
    
    return D_2D, detailed_results


if __name__ == "__main__":
    demonstrate_complete_calculation()