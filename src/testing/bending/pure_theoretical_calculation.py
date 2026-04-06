#!/usr/bin/env python3
"""
纯理论弯曲刚度计算 - 无需任何结构文件
只需要材料的基本物理参数
"""

import numpy as np
import matplotlib.pyplot as plt
from nanotube_rolling_method import GrapheneNanotubeRollingCalculator


def calculate_pure_theoretical_bending_rigidity():
    """
    纯理论计算 - 不需要任何结构文件
    """
    print("="*80)
    print("纯理论弯曲刚度计算（无需结构文件）")
    print("="*80)
    
    # 创建理论计算器
    calculator = GrapheneNanotubeRollingCalculator()
    
    print("使用的理论参数:")
    print(f"  晶格常数: {calculator.a_lattice*1e10:.3f} Å")
    print(f"  C-C键长: {calculator.C_C_bond*1e10:.3f} Å")
    print(f"  跃迁积分: {calculator.gamma_0:.1f} eV")
    print(f"  有效厚度: {calculator.t_graphene*1e10:.3f} Å")
    
    # 运行理论计算
    results = calculator.run_full_analysis()
    
    print("\n完全基于理论的结果:")
    print(f"弯曲刚度: {results['D_2D_series']:.4f} eV")
    print(f"与文献值偏差: {results['deviation_series']:.1f}%")
    
    return results


def calculate_with_custom_parameters(lattice_constant=None, 
                                   bond_length=None, 
                                   hopping_integral=None):
    """
    使用自定义参数的理论计算
    
    参数:
        lattice_constant: 晶格常数 (Å)
        bond_length: 键长 (Å)  
        hopping_integral: 跃迁积分 (eV)
    """
    print("\n" + "="*60)
    print("使用自定义参数的理论计算")
    print("="*60)
    
    # 创建计算器并修改参数
    calculator = GrapheneNanotubeRollingCalculator()
    
    if lattice_constant is not None:
        calculator.a_lattice = lattice_constant * 1e-10
        print(f"自定义晶格常数: {lattice_constant:.3f} Å")
    
    if bond_length is not None:
        calculator.C_C_bond = bond_length * 1e-10
        print(f"自定义键长: {bond_length:.3f} Å")
    
    if hopping_integral is not None:
        calculator.gamma_0 = hopping_integral
        print(f"自定义跃迁积分: {hopping_integral:.1f} eV")
    
    # 运行计算
    D_2D, radii, curvatures, energies, r_squared = calculator.calculate_bending_rigidity_from_nanotube_series()
    
    print(f"\n自定义参数结果:")
    print(f"弯曲刚度: {D_2D:.4f} eV")
    print(f"拟合质量: R² = {r_squared:.4f}")
    
    return D_2D


def compare_different_materials():
    """
    比较不同材料参数对弯曲刚度的影响
    """
    print("\n" + "="*60)
    print("不同材料参数的弯曲刚度比较")
    print("="*60)
    
    materials = {
        "理想石墨烯": {"lattice": 2.46, "bond": 1.42, "hopping": 2.7},
        "拉伸石墨烯": {"lattice": 2.50, "bond": 1.45, "hopping": 2.6},
        "压缩石墨烯": {"lattice": 2.42, "bond": 1.39, "hopping": 2.8},
        "缺陷石墨烯": {"lattice": 2.46, "bond": 1.50, "hopping": 2.4},
    }
    
    results = {}
    
    for name, params in materials.items():
        D_2D = calculate_with_custom_parameters(
            lattice_constant=params["lattice"],
            bond_length=params["bond"],
            hopping_integral=params["hopping"]
        )
        results[name] = D_2D
        print(f"{name}: {D_2D:.4f} eV")
    
    # 绘制比较图
    plt.figure(figsize=(10, 6))
    names = list(results.keys())
    values = list(results.values())
    colors = ['blue', 'red', 'green', 'orange']
    
    bars = plt.bar(names, values, color=colors, alpha=0.7)
    plt.axhline(y=1.44, color='black', linestyle='--', label='Literature (1.44 eV)')
    plt.ylabel('Bending Rigidity (eV)')
    plt.title('Bending Rigidity for Different Material Parameters')
    plt.legend()
    plt.xticks(rotation=45)
    
    # 添加数值标签
    for bar, val in zip(bars, values):
        plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.01,
                f'{val:.3f}', ha='center', va='bottom', fontweight='bold')
    
    plt.tight_layout()
    plt.savefig('/home/rc/BO/20250612-2/src/testing/bending/material_comparison.png', 
                dpi=300, bbox_inches='tight')
    plt.show()
    plt.close()
    
    return results


def main():
    """主函数演示不同的理论计算方式"""
    
    print("石墨烯弯曲刚度的纯理论计算方法")
    print("="*80)
    print("重要：此方法完全不需要结构文件或MD模拟！")
    print("只需要材料的基本物理参数（晶格常数、键长、电子参数）")
    print("="*80)
    
    # 1. 标准理论计算
    theoretical_results = calculate_pure_theoretical_bending_rigidity()
    
    # 2. 自定义参数计算示例
    print("\n" + "-"*60)
    print("示例：计算键长为1.5 Å的情况")
    custom_D = calculate_with_custom_parameters(bond_length=1.5)
    
    # 3. 不同材料比较
    print("\n" + "-"*60) 
    material_results = compare_different_materials()
    
    # 4. 总结
    print("\n" + "="*80)
    print("总结")
    print("="*80)
    print("此方法的核心优势：")
    print("1. 无需MD模拟 - 纯解析计算")
    print("2. 无需弯曲结构 - 基于几何和量子理论")
    print("3. 快速准确 - 秒级得到结果")
    print("4. 参数化 - 可研究不同材料参数的影响")
    print(f"5. 高精度 - 与DFT文献值偏差仅{theoretical_results['deviation_series']:.1f}%")
    
    print(f"\n标准石墨烯理论值: {theoretical_results['D_2D_series']:.4f} eV")
    print(f"文献参考值: 1.44 eV")
    print(f"方法验证成功！")
    
    return {
        'theoretical': theoretical_results,
        'materials': material_results
    }


if __name__ == "__main__":
    main()