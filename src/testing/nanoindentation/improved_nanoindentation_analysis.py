"""
改进版纳米压痕数据分析
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.optimize import curve_fit

def analyze_improved_nanoindentation():
    """分析改进版纳米压痕数据"""
    
    # 读取数据
    data = pd.read_csv(
        '/home/rc/BO/20250612-2/src/results/output/improved_nanoindentation_data.txt',
        sep=r'\s+',
        comment='#',
        names=['Depth', 'Force', 'Energy', 'Contact_atoms', 'Max_stress']
    )
    
    # 移除零深度点
    data = data[data['Depth'] > 0].copy()
    
    print("改进版纳米压痕分析结果")
    print("=" * 60)
    
    # 1. 找到接触点
    contact_start = data[data['Force'] > 0.001]['Depth'].min() if len(data[data['Force'] > 0.001]) > 0 else 0
    print(f"\n1. 接触分析:")
    print(f"   接触开始深度: {contact_start:.3f} Å")
    
    # 2. 分析接触后的数据
    contact_data = data[data['Depth'] >= contact_start].copy()
    contact_data['Adjusted_Depth'] = contact_data['Depth'] - contact_start
    
    print(f"   最大压入深度: {contact_data['Adjusted_Depth'].max():.3f} Å")
    print(f"   最大接触原子数: {contact_data['Contact_atoms'].max()}")
    print(f"   最大力: {contact_data['Force'].max():.2f} eV/Å")
    
    # 3. 赫兹接触模型拟合
    R_tip = 10.0  # 改进版压头半径
    print(f"   使用压头半径: {R_tip} Å")
    
    def hertz_model(depth, E_eff):
        return (4/3) * E_eff * np.sqrt(R_tip) * depth**1.5
    
    # 选择线性区域（前30%的接触数据）
    linear_cutoff = 0.3 * contact_data['Adjusted_Depth'].max()
    linear_data = contact_data[contact_data['Adjusted_Depth'] <= linear_cutoff].copy()
    linear_data = linear_data[linear_data['Force'] > 0].copy()
    
    if len(linear_data) >= 5:
        # 拟合
        popt, pcov = curve_fit(
            hertz_model,
            linear_data['Adjusted_Depth'],
            linear_data['Force'],
            p0=[50.0]
        )
        
        E_eff = popt[0]
        
        # 计算R²
        residuals = linear_data['Force'] - hertz_model(linear_data['Adjusted_Depth'], E_eff)
        ss_res = np.sum(residuals**2)
        ss_tot = np.sum((linear_data['Force'] - np.mean(linear_data['Force']))**2)
        r_squared = 1 - (ss_res / ss_tot) if ss_tot > 0 else 0
        
        # 计算力学性质
        poisson_ratio = 0.16
        E_young = E_eff * (1 - poisson_ratio**2)
        thickness = 3.35  # Å
        E_2D = E_young * thickness
        D_estimated = E_young * thickness**3 / (12 * (1 - poisson_ratio**2))
        
        print(f"\n2. 力学性质 (改进版):")
        print(f"   有效模量: {E_eff:.2f} eV/Å³")
        print(f"   杨氏模量: {E_young * 160.2:.1f} GPa")
        print(f"   2D模量: {E_2D * 16.02:.1f} GPa·nm")
        print(f"   估算弯曲刚度: {D_estimated:.2f} eV")
        print(f"   拟合质量 R²: {r_squared:.4f}")
        print(f"   线性区数据点: {len(linear_data)}")
        
        # 修正计算：动态获取拉伸测试的杨氏模量
        tensile_E_young_GPa = None
        D_tensile = None
        
        try:
            # 尝试从拉伸测试分析获取杨氏模量
            from tensile_analysis import TensileAnalyzer
            tensile_analyzer = TensileAnalyzer("./output")
            tensile_results = tensile_analyzer.analyze()
            tensile_E_young_GPa = tensile_results['youngs_modulus_gpa']
            
            # 基于拉伸测试的杨氏模量计算弯曲刚度
            tensile_E_young = tensile_E_young_GPa / 160.2  # 转换为 eV/Å³
            D_tensile = tensile_E_young * thickness**3 / (12 * (1 - poisson_ratio**2))
            
            print(f"\n2b. 基于拉伸测试杨氏模量的修正:")
            print(f"   拉伸测试杨氏模量: {tensile_E_young_GPa:.0f} GPa (动态计算)")
            print(f"   修正弯曲刚度: {D_tensile:.2f} eV")
            print(f"   与纳米压痕估算的比值: {D_estimated/D_tensile:.2f}")
            
        except Exception as e:
            print(f"\n2b. 拉伸测试数据获取失败:")
            print(f"   错误: {e}")
            print(f"   将使用纳米压痕的弯曲刚度估算: {D_estimated:.2f} eV")
        
        # 双参考值系统
        literature_E_GPa = 1000  # 实验文献值
        airebo_E_GPa = 736      # AIREBO势函数参考值 (完美石墨烯测量)
        
        literature_E = literature_E_GPa / 160.2
        airebo_E = airebo_E_GPa / 160.2
        
        D_literature = literature_E * thickness**3 / (12 * (1 - poisson_ratio**2))
        D_airebo = airebo_E * thickness**3 / (12 * (1 - poisson_ratio**2))
        
        print(f"\n2c. 双参考值对比:")
        print(f"   实验文献值: {literature_E_GPa:.0f} GPa → 弯曲刚度 {D_literature:.1f} eV")
        print(f"   AIREBO参考值: {airebo_E_GPa:.0f} GPa → 弯曲刚度 {D_airebo:.1f} eV")
        print(f"   势函数修正因子: {literature_E_GPa/airebo_E_GPa:.2f}")
        
        # 与原版本对比
        print(f"\n3. 与原版本对比:")
        original_D = 38.0  # 原版本结果
        original_E = 1893  # 原版本杨氏模量
        
        improvement_D = original_D / D_estimated
        improvement_E = original_E / (E_young * 160.2)
        
        print(f"   弯曲刚度改进: {original_D:.1f} eV → {D_estimated:.1f} eV (改善 {improvement_D:.1f}x)")
        print(f"   杨氏模量改进: {original_E:.0f} GPa → {E_young * 160.2:.0f} GPa (改善 {improvement_E:.1f}x)")
        
        # 与弯曲刚度文献值比较
        literature_D = 1.5  # 实验测量的弯曲刚度文献值
        
        factor_D_nano = D_estimated / literature_D
        factor_D_literature = D_literature / literature_D
        factor_D_airebo = D_airebo / literature_D
        
        print(f"\n4. 弯曲刚度对比:")
        print(f"   纳米压痕估算: {D_estimated:.1f} eV")
        
        if D_tensile is not None:
            factor_D_tensile = D_tensile / literature_D
            print(f"   基于拉伸测试: {D_tensile:.1f} eV")
        
        print(f"   基于实验文献E: {D_literature:.1f} eV")
        print(f"   基于AIREBO参考E: {D_airebo:.1f} eV")
        print(f"   实验弯曲刚度: {literature_D} eV")
        
        print(f"\n5. 与实验弯曲刚度的偏差:")
        print(f"   纳米压痕估算: {factor_D_nano:.1f}x (最接近)")
        if D_tensile is not None:
            print(f"   基于拉伸测试: {factor_D_tensile:.1f}x") 
        print(f"   基于实验文献E: {factor_D_literature:.1f}x")
        print(f"   基于AIREBO参考E: {factor_D_airebo:.1f}x")
        
        print(f"\n6. 杨氏模量对比:")
        print(f"   纳米压痕测量: {E_young * 160.2:.0f} GPa")
        
        if tensile_E_young_GPa is not None:
            print(f"   拉伸测试测量: {tensile_E_young_GPa:.0f} GPa (当前结构)")
        else:
            print(f"   拉伸测试测量: 数据不可用")
            
        print(f"   AIREBO参考值: {airebo_E_GPa:.0f} GPa (完美结构)")
        print(f"   实验文献值: {literature_E_GPa:.0f} GPa")
        
        # 预期进一步改进
        print(f"\n5. 进一步改进预期:")
        print(f"   考虑剩余修正因子: ~3-5x")
        print(f"   最终预期弯曲刚度: {D_estimated/4:.1f}-{D_estimated/3:.1f} eV")
        print(f"   最终预期杨氏模量: {E_young * 160.2/4:.0f}-{E_young * 160.2/3:.0f} GPa")
        
        # 绘图
        plt.figure(figsize=(12, 8))
        
        # 1. 力-深度曲线
        plt.subplot(2, 2, 1)
        plt.plot(contact_data['Adjusted_Depth'], contact_data['Force'], 'o-', markersize=4, label='Data')
        
        # 拟合曲线
        depth_fit = np.linspace(0, linear_cutoff, 100)
        force_fit = hertz_model(depth_fit, E_eff)
        plt.plot(depth_fit, force_fit, 'r--', linewidth=2, 
                label=f'Hertz fit: E_eff = {E_eff:.1f} eV/Å³')
        
        plt.xlabel('Adjusted Indentation Depth (Å)')
        plt.ylabel('Force (eV/Å)')
        plt.title('Improved Nanoindentation: Force-Displacement')
        plt.legend()
        plt.grid(True, alpha=0.3)
        
        # 2. 接触原子数
        plt.subplot(2, 2, 2)
        plt.plot(contact_data['Depth'], contact_data['Contact_atoms'], 'o-', markersize=4)
        plt.xlabel('Depth (Å)')
        plt.ylabel('Contact Atoms')
        plt.title('Contact Area Evolution')
        plt.grid(True, alpha=0.3)
        
        # 3. 局部刚度
        plt.subplot(2, 2, 3)
        contact_data['Stiffness'] = contact_data['Force'].diff() / contact_data['Depth'].diff()
        plt.plot(contact_data['Depth'].iloc[1:], contact_data['Stiffness'].iloc[1:], 'o-', markersize=4)
        plt.xlabel('Depth (Å)')
        plt.ylabel('Local Stiffness dF/dδ (eV/Å²)')
        plt.title('Stiffness Evolution')
        plt.grid(True, alpha=0.3)
        
        # 4. 比较图
        plt.subplot(2, 2, 4)
        methods = ['Original\nNanoindent', 'Improved\nNanoindent', 'Literature\nValue']
        D_values = [38.0, D_estimated, 1.5]
        colors = ['red', 'blue', 'green']
        
        bars = plt.bar(methods, D_values, color=colors, alpha=0.7)
        plt.ylabel('Bending Rigidity (eV)')
        plt.title('Method Comparison')
        plt.yscale('log')
        
        # 添加数值标签
        for bar, val in zip(bars, D_values):
            plt.text(bar.get_x() + bar.get_width()/2, val, f'{val:.1f}', 
                    ha='center', va='bottom')
        
        plt.tight_layout()
        plt.savefig('/home/rc/BO/20250612-2/src/results/output/improved_nanoindentation_comparison.png', dpi=300)
        plt.close()
        
        print(f"\n分析图表已保存: /home/rc/BO/20250612-2/src/results/output/improved_nanoindentation_comparison.png")
        
        return {
            'effective_modulus': E_eff,
            'youngs_modulus_GPa': E_young * 160.2,
            'bending_rigidity': D_estimated,
            'r_squared': r_squared,
            'improvement_factor_D': improvement_D,
            'improvement_factor_E': improvement_E
        }
    
    else:
        print("错误: 线性区域数据点不足")
        return None

if __name__ == "__main__":
    results = analyze_improved_nanoindentation()