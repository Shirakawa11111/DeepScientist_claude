#!/usr/bin/env python3
"""
通用弯曲刚度计算器
可以处理任何LAMMPS结构文件，计算其弯曲刚度
"""

import numpy as np
import matplotlib.pyplot as plt
import os
from pathlib import Path
from nanotube_rolling_method import GrapheneNanotubeRollingCalculator


def calculate_bending_rigidity_for_structure(data_file_path, 
                                           use_defect_correction=True,
                                           plot_results=True,
                                           save_results=True):
    """
    为给定的LAMMPS结构文件计算弯曲刚度
    
    参数:
        data_file_path: LAMMPS data文件路径
        use_defect_correction: 是否使用缺陷修正
        plot_results: 是否生成图表
        save_results: 是否保存结果
    
    返回:
        results: 包含所有计算结果的字典
    """
    
    print(f"\\n{'='*80}")
    print(f"计算结构弯曲刚度: {Path(data_file_path).name}")
    print(f"{'='*80}")
    
    # 1. 读取和分析结构
    structure_data = read_structure_file(data_file_path)
    structure_analysis = analyze_structure_properties(structure_data)
    
    # 2. 使用理论方法计算
    theory_calculator = GrapheneNanotubeRollingCalculator()
    theory_results = theory_calculator.calculate_bending_rigidity_from_nanotube_series()
    D_2D_pristine = theory_results[0]
    
    # 3. 应用结构修正
    if use_defect_correction:
        correction_factor = calculate_structure_correction(structure_analysis)
        D_2D_corrected = D_2D_pristine * correction_factor
    else:
        correction_factor = 1.0
        D_2D_corrected = D_2D_pristine
    
    # 4. 计算相关性质
    properties = calculate_related_properties(D_2D_corrected, structure_analysis)
    
    # 5. 整理结果
    results = {
        'file_path': data_file_path,
        'structure_analysis': structure_analysis,
        'D_2D_pristine': D_2D_pristine,
        'D_2D_corrected': D_2D_corrected,
        'correction_factor': correction_factor,
        'properties': properties,
        'theory_results': theory_results
    }
    
    # 6. 输出结果
    print_results_summary(results)
    
    # 7. 生成图表
    if plot_results:
        plot_structure_analysis(results, structure_data)
    
    # 8. 保存结果
    if save_results:
        save_results_to_file(results)
    
    return results


def read_structure_file(file_path):
    """读取LAMMPS结构文件"""
    print(f"读取结构文件: {file_path}")
    
    with open(file_path, 'r') as f:
        lines = f.readlines()
    
    # 解析基本信息
    n_atoms = 0
    box_dims = {}
    atoms = []
    
    # 读取原子数
    for line in lines[:10]:
        if 'atoms' in line:
            n_atoms = int(line.split()[0])
            break
    
    # 读取盒子尺寸
    for line in lines:
        if 'xlo xhi' in line:
            xlo, xhi = map(float, line.split()[:2])
            box_dims['Lx'] = xhi - xlo
        elif 'ylo yhi' in line:
            ylo, yhi = map(float, line.split()[:2])
            box_dims['Ly'] = yhi - ylo
        elif 'zlo zhi' in line:
            zlo, zhi = map(float, line.split()[:2])
            box_dims['Lz'] = zhi - zlo
    
    # 读取原子坐标
    atom_section = False
    for line in lines:
        if line.strip() == 'Atoms':
            atom_section = True
            continue
        elif atom_section and line.strip() == '':
            continue
        elif atom_section and len(line.split()) >= 5:
            parts = line.split()
            atom_id = int(parts[0])
            atom_type = int(parts[1])
            x, y, z = map(float, parts[2:5])
            atoms.append([x, y, z])
    
    structure_data = {
        'n_atoms': n_atoms,
        'box_dimensions': box_dims,
        'coordinates': np.array(atoms),
        'file_path': file_path
    }
    
    print(f"  原子数: {n_atoms}")
    print(f"  盒子尺寸: {box_dims['Lx']:.1f} × {box_dims['Ly']:.1f} × {box_dims['Lz']:.1f} Å³")
    
    return structure_data


def analyze_structure_properties(structure_data):
    """分析结构性质"""
    coords = structure_data['coordinates']
    box_dims = structure_data['box_dimensions']
    n_atoms = structure_data['n_atoms']
    
    # 计算面积和密度
    area = box_dims['Lx'] * box_dims['Ly']
    density = n_atoms / area
    
    # 计算平均键长（使用邻近原子）
    bond_lengths = []
    sample_size = min(200, len(coords))  # 样本大小
    
    for i in range(0, sample_size, 10):  # 每10个原子采样一个
        distances = []
        for j in range(len(coords)):
            if i != j:
                # 考虑周期性边界条件
                dx = coords[i, 0] - coords[j, 0]
                dy = coords[i, 1] - coords[j, 1]
                dz = coords[i, 2] - coords[j, 2]
                
                # 最小镜像约定
                if dx > box_dims['Lx']/2:
                    dx -= box_dims['Lx']
                elif dx < -box_dims['Lx']/2:
                    dx += box_dims['Lx']
                
                if dy > box_dims['Ly']/2:
                    dy -= box_dims['Ly']
                elif dy < -box_dims['Ly']/2:
                    dy += box_dims['Ly']
                
                dist = np.sqrt(dx**2 + dy**2 + dz**2)
                distances.append(dist)
        
        # 取最近的3-4个邻居
        distances.sort()
        bond_lengths.extend(distances[0:min(4, len(distances))])
    
    # 过滤异常值（键长应该在1.0-2.0 Å之间）
    bond_lengths = [b for b in bond_lengths if 1.0 < b < 2.5]
    avg_bond_length = np.mean(bond_lengths) if bond_lengths else 1.42
    
    # 结构平整度
    z_variation = np.std(coords[:, 2])
    
    # 与理想石墨烯比较
    ideal_density = 4 / (3 * np.sqrt(3) * 1.42**2)  # atoms/Å²
    density_ratio = density / ideal_density
    bond_ratio = avg_bond_length / 1.42
    
    analysis = {
        'n_atoms': n_atoms,
        'area': area,
        'density': density,
        'avg_bond_length': avg_bond_length,
        'z_variation': z_variation,
        'density_ratio': density_ratio,
        'bond_ratio': bond_ratio,
        'box_dimensions': box_dims
    }
    
    print(f"\\n结构分析:")
    print(f"  面积: {area:.1f} Å²")
    print(f"  密度: {density:.4f} atoms/Å² (理想值: {ideal_density:.4f})")
    print(f"  密度比: {density_ratio:.3f}")
    print(f"  平均键长: {avg_bond_length:.3f} Å")
    print(f"  键长比: {bond_ratio:.3f}")
    print(f"  z方向变化: {z_variation:.4f} Å")
    
    return analysis


def calculate_structure_correction(structure_analysis):
    """计算结构修正因子"""
    density_ratio = structure_analysis['density_ratio']
    bond_ratio = structure_analysis['bond_ratio']
    z_variation = structure_analysis['z_variation']
    
    # 基于经验公式的修正
    # 1. 密度修正：密度降低会增加弯曲刚度（缺陷使结构更容易弯曲）
    density_correction = 1.0 / max(0.5, density_ratio)
    
    # 2. 键长修正：键长增加会降低弯曲刚度
    bond_correction = 1.0 / max(0.8, bond_ratio)
    
    # 3. 平整度修正：不平整结构弯曲刚度降低
    flatness_correction = 1.0 / (1.0 + z_variation * 0.1)
    
    # 综合修正（保守估计）
    total_correction = (density_correction * bond_correction * flatness_correction) ** 0.5
    
    # 限制修正范围在合理区间
    total_correction = np.clip(total_correction, 0.5, 2.0)
    
    print(f"\\n修正因子计算:")
    print(f"  密度修正: {density_correction:.3f}")
    print(f"  键长修正: {bond_correction:.3f}")
    print(f"  平整度修正: {flatness_correction:.3f}")
    print(f"  总修正因子: {total_correction:.3f}")
    
    return total_correction


def calculate_related_properties(D_2D, structure_analysis):
    """计算相关性质"""
    thickness = 3.35  # Å
    
    # 3D弯曲刚度
    D_3D = D_2D / thickness  # eV·Å
    
    # 弯曲模量估算
    poisson_ratio = 0.16
    # 使用修正的公式: E = 12D(1-ν²)/h²
    E_bending = 12 * D_3D * (1 - poisson_ratio**2) / (thickness**2)  # eV/Å
    
    # 转换为GPa
    # 1 eV/Å = 1.602×10⁻¹⁹ J / 10⁻¹⁰ m = 1.602×10⁻⁹ N/m = 1.602 GPa
    E_bending_GPa = E_bending * 1.602
    
    properties = {
        'D_3D': D_3D,
        'bending_modulus_eV_per_A': E_bending,
        'bending_modulus_GPa': E_bending_GPa,
        'thickness': thickness
    }
    
    return properties


def print_results_summary(results):
    """打印结果汇总"""
    print(f"\\n{'='*60}")
    print("计算结果汇总")
    print(f"{'='*60}")
    
    analysis = results['structure_analysis']
    
    print(f"结构信息:")
    print(f"  文件: {Path(results['file_path']).name}")
    print(f"  原子数: {analysis['n_atoms']}")
    print(f"  面积: {analysis['area']:.1f} Å²")
    print(f"  密度比: {analysis['density_ratio']:.3f}")
    print(f"  键长比: {analysis['bond_ratio']:.3f}")
    
    print(f"\\n弯曲刚度:")
    print(f"  理论值 (完美): {results['D_2D_pristine']:.4f} eV")
    print(f"  结构修正后: {results['D_2D_corrected']:.4f} eV")
    print(f"  修正因子: {results['correction_factor']:.4f}")
    print(f"  文献参考值: 1.44 eV")
    
    deviation = abs(results['D_2D_corrected'] - 1.44) / 1.44 * 100
    print(f"  与文献值偏差: {deviation:.1f}%")
    
    props = results['properties']
    print(f"\\n其他性质:")
    print(f"  3D弯曲刚度: {props['D_3D']:.4f} eV·Å")
    print(f"  弯曲模量: {props['bending_modulus_GPa']:.2f} GPa")


def plot_structure_analysis(results, structure_data):
    """绘制结构分析图"""
    coords = structure_data['coordinates']
    
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(14, 10))
    
    # 1. 结构可视化
    scatter = ax1.scatter(coords[:, 0], coords[:, 1], s=0.5, alpha=0.6, 
                         c=coords[:, 2], cmap='viridis')
    ax1.set_xlabel('X (Å)')
    ax1.set_ylabel('Y (Å)')
    ax1.set_title('Structure Visualization (colored by Z)')
    ax1.set_aspect('equal')
    plt.colorbar(scatter, ax=ax1, label='Z (Å)')
    
    # 2. 性质比较
    analysis = results['structure_analysis']
    comparisons = ['Density\\nRatio', 'Bond Length\\nRatio', 'Bending Rigidity\\n(vs 1.44 eV)']
    structure_values = [
        analysis['density_ratio'],
        analysis['bond_ratio'],
        results['D_2D_corrected'] / 1.44
    ]
    ideal_line = [1.0] * len(comparisons)
    
    x = np.arange(len(comparisons))
    width = 0.6
    
    bars = ax2.bar(x, structure_values, width, alpha=0.7, 
                   color=['blue' if v > 0.9 and v < 1.1 else 'red' for v in structure_values])
    ax2.axhline(y=1.0, color='green', linestyle='--', alpha=0.7, label='Ideal Value')
    ax2.set_ylabel('Ratio to Ideal')
    ax2.set_title('Structure Quality Assessment')
    ax2.set_xticks(x)
    ax2.set_xticklabels(comparisons)
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    
    # 添加数值标签
    for bar, val in zip(bars, structure_values):
        ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.02,
                f'{val:.3f}', ha='center', va='bottom', fontweight='bold')
    
    # 3. 弯曲刚度对比
    methods = ['Theory\\n(Pristine)', 'Structure\\nCorrected', 'Literature\\nValue']
    values = [results['D_2D_pristine'], results['D_2D_corrected'], 1.44]
    colors = ['blue', 'red', 'green']
    
    bars = ax3.bar(methods, values, color=colors, alpha=0.7)
    ax3.set_ylabel('Bending Rigidity (eV)')
    ax3.set_title('Bending Rigidity Comparison')
    ax3.grid(True, alpha=0.3)
    
    for bar, val in zip(bars, values):
        ax3.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.02,
                f'{val:.3f}', ha='center', va='bottom', fontweight='bold')
    
    # 4. Z坐标分布
    ax4.hist(coords[:, 2], bins=50, alpha=0.7, edgecolor='black', color='skyblue')
    ax4.set_xlabel('Z Coordinate (Å)')
    ax4.set_ylabel('Number of Atoms')
    ax4.set_title('Z-direction Distribution')
    ax4.grid(True, alpha=0.3)
    
    z_mean = np.mean(coords[:, 2])
    z_std = np.std(coords[:, 2])
    ax4.axvline(z_mean, color='red', linestyle='--', linewidth=2, label=f'Mean: {z_mean:.3f}')
    ax4.text(0.7, 0.8, f'Std: {z_std:.4f} Å', transform=ax4.transAxes, 
             bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
    ax4.legend()
    
    plt.tight_layout()
    
    # 保存图表
    output_path = results['file_path'].replace('.data', '_bending_analysis.png')
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    print(f"\\n分析图表已保存: {output_path}")
    plt.close()


def save_results_to_file(results):
    """保存结果到文件"""
    output_file = results['file_path'].replace('.data', '_bending_results.txt')
    
    with open(output_file, 'w') as f:
        f.write("Bending Rigidity Analysis Results\\n")
        f.write("="*50 + "\\n\\n")
        
        f.write(f"Input file: {results['file_path']}\\n")
        import datetime
        f.write(f"Analysis date: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\\n\\n")
        
        analysis = results['structure_analysis']
        f.write("Structure Properties:\\n")
        f.write(f"  Number of atoms: {analysis['n_atoms']}\\n")
        f.write(f"  Area: {analysis['area']:.2f} Å²\\n")
        f.write(f"  Density: {analysis['density']:.4f} atoms/Å²\\n")
        f.write(f"  Average bond length: {analysis['avg_bond_length']:.3f} Å\\n")
        f.write(f"  Z-direction variation: {analysis['z_variation']:.4f} Å\\n")
        f.write(f"  Density ratio: {analysis['density_ratio']:.3f}\\n")
        f.write(f"  Bond length ratio: {analysis['bond_ratio']:.3f}\\n\\n")
        
        f.write("Bending Rigidity Results:\\n")
        f.write(f"  Theoretical (pristine): {results['D_2D_pristine']:.4f} eV\\n")
        f.write(f"  Structure corrected: {results['D_2D_corrected']:.4f} eV\\n")
        f.write(f"  Correction factor: {results['correction_factor']:.4f}\\n")
        f.write(f"  Literature reference: 1.44 eV\\n")
        
        deviation = abs(results['D_2D_corrected'] - 1.44) / 1.44 * 100
        f.write(f"  Deviation from literature: {deviation:.1f}%\\n\\n")
        
        props = results['properties']
        f.write("Related Properties:\\n")
        f.write(f"  3D bending rigidity: {props['D_3D']:.4f} eV·Å\\n")
        f.write(f"  Bending modulus: {props['bending_modulus_GPa']:.2f} GPa\\n")
    
    print(f"结果已保存到: {output_file}")


# 简化的批量处理函数
def batch_calculate_bending_rigidity(directory_path, file_pattern="*.data"):
    """批量计算目录中所有结构文件的弯曲刚度"""
    import glob
    
    data_files = glob.glob(os.path.join(directory_path, file_pattern))
    
    if not data_files:
        print(f"在 {directory_path} 中没有找到匹配 {file_pattern} 的文件")
        return []
    
    results_list = []
    
    for data_file in data_files:
        try:
            results = calculate_bending_rigidity_for_structure(
                data_file, 
                use_defect_correction=True,
                plot_results=True,
                save_results=True
            )
            results_list.append(results)
        except Exception as e:
            print(f"处理文件 {data_file} 时出错: {e}")
    
    return results_list


if __name__ == "__main__":
    # 测试单个文件
    test_file = "/home/rc/BO/20250612-2/src/testing/bending/orginal_reconstructed_from_xpfc.data"
    
    if os.path.exists(test_file):
        results = calculate_bending_rigidity_for_structure(test_file)
    else:
        print(f"测试文件不存在: {test_file}")
        
        # 如果测试文件不存在，可以尝试批量处理
        directory = "/home/rc/BO/20250612-2/src/testing/bending/"
        print(f"\\n尝试批量处理目录: {directory}")
        batch_results = batch_calculate_bending_rigidity(directory)