#!/usr/bin/env python3
"""
将碳纳米管卷曲理论方法应用到具体的石墨烯结构
从LAMMPS data文件中提取结构信息，然后使用理论方法计算弯曲刚度
"""

import numpy as np
import matplotlib.pyplot as plt
from nanotube_rolling_method import GrapheneNanotubeRollingCalculator


class StructureBasedBendingCalculator:
    """基于具体结构的弯曲刚度计算器"""
    
    def __init__(self, data_file_path):
        self.data_file_path = data_file_path
        self.atoms = []
        self.box_dimensions = {}
        self.n_atoms = 0
        
        # 初始化理论计算器
        self.theory_calculator = GrapheneNanotubeRollingCalculator()
        
    def read_lammps_data(self):
        """读取LAMMPS data文件"""
        print(f"读取结构文件: {self.data_file_path}")
        
        with open(self.data_file_path, 'r') as f:
            lines = f.readlines()
        
        # 解析原子数
        for line in lines[:10]:
            if 'atoms' in line:
                self.n_atoms = int(line.split()[0])
                break
        
        # 解析盒子尺寸
        for line in lines:
            if 'xlo xhi' in line:
                xlo, xhi = map(float, line.split()[:2])
                self.box_dimensions['Lx'] = xhi - xlo
            elif 'ylo yhi' in line:
                ylo, yhi = map(float, line.split()[:2])
                self.box_dimensions['Ly'] = yhi - ylo
            elif 'zlo zhi' in line:
                zlo, zhi = map(float, line.split()[:2])
                self.box_dimensions['Lz'] = zhi - zlo
        
        # 解析原子坐标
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
                self.atoms.append([atom_id, atom_type, x, y, z])
        
        self.atoms = np.array(self.atoms)
        
        print(f"成功读取结构:")
        print(f"  原子数: {self.n_atoms}")
        print(f"  盒子尺寸: Lx={self.box_dimensions['Lx']:.2f} Å, "
              f"Ly={self.box_dimensions['Ly']:.2f} Å, Lz={self.box_dimensions['Lz']:.2f} Å")
        
        return self.atoms, self.box_dimensions
    
    def analyze_structure_properties(self):
        """分析结构性质"""
        if len(self.atoms) == 0:
            self.read_lammps_data()
        
        # 计算密度
        area = self.box_dimensions['Lx'] * self.box_dimensions['Ly']  # Å²
        density = self.n_atoms / area  # atoms/Å²
        
        # 估算平均键长（分析最近邻距离）
        coords = self.atoms[:, 2:5]  # x, y, z坐标
        
        # 计算前100个原子的最近邻距离（避免计算量过大）
        sample_size = min(100, len(coords))
        bond_lengths = []
        
        for i in range(sample_size):
            distances = []
            for j in range(len(coords)):
                if i != j:
                    # 考虑周期性边界条件
                    dx = coords[i, 0] - coords[j, 0]
                    dy = coords[i, 1] - coords[j, 1]
                    
                    # 最小镜像约定
                    if dx > self.box_dimensions['Lx']/2:
                        dx -= self.box_dimensions['Lx']
                    elif dx < -self.box_dimensions['Lx']/2:
                        dx += self.box_dimensions['Lx']
                    
                    if dy > self.box_dimensions['Ly']/2:
                        dy -= self.box_dimensions['Ly']
                    elif dy < -self.box_dimensions['Ly']/2:
                        dy += self.box_dimensions['Ly']
                    
                    dz = coords[i, 2] - coords[j, 2]
                    dist = np.sqrt(dx**2 + dy**2 + dz**2)
                    distances.append(dist)
            
            # 找到最近的3个邻居（石墨烯每个原子有3个邻居）
            distances.sort()
            bond_lengths.extend(distances[:3])
        
        avg_bond_length = np.mean(bond_lengths)
        
        # 分析结构的规整性
        coord_std = np.std(self.atoms[:, 4])  # z坐标的标准差
        
        structure_info = {
            'n_atoms': self.n_atoms,
            'area': area,
            'density': density,
            'avg_bond_length': avg_bond_length,
            'z_variation': coord_std,
            'box_dimensions': self.box_dimensions
        }
        
        print(f"\\n结构分析结果:")
        print(f"  面积: {area:.2f} Å²")
        print(f"  原子密度: {density:.4f} atoms/Å²")
        print(f"  平均键长: {avg_bond_length:.3f} Å")
        print(f"  z方向变化: {coord_std:.4f} Å")
        
        return structure_info
    
    def calculate_effective_parameters(self, structure_info):
        """计算适用于该结构的有效参数"""
        
        # 1. 检查结构是否接近理想石墨烯
        ideal_density = 4 / (3 * np.sqrt(3) * 1.42**2)  # atoms/Å² for perfect graphene
        ideal_bond_length = 1.42  # Å
        
        density_ratio = structure_info['density'] / ideal_density
        bond_ratio = structure_info['avg_bond_length'] / ideal_bond_length
        
        print(f"\\n与理想石墨烯的比较:")
        print(f"  密度比: {density_ratio:.3f}")
        print(f"  键长比: {bond_ratio:.3f}")
        
        # 2. 根据结构特征调整参数
        effective_params = {
            'lattice_constant': self.theory_calculator.a_lattice * bond_ratio,
            'bond_length': structure_info['avg_bond_length'] * 1e-10,  # 转换为米
            'gamma_0': self.theory_calculator.gamma_0,  # 可以根据应变调整
            'area': structure_info['area'] * 1e-20,  # 转换为m²
            'defect_factor': 1.0 / density_ratio  # 缺陷修正因子
        }
        
        # 3. 评估结构质量
        if structure_info['z_variation'] > 0.5:
            print(f"  警告: 结构不平整 (z变化: {structure_info['z_variation']:.3f} Å)")
        
        if abs(density_ratio - 1.0) > 0.1:
            print(f"  警告: 密度偏离理想值较大")
        
        if abs(bond_ratio - 1.0) > 0.05:
            print(f"  警告: 键长偏离理想值")
        
        return effective_params
    
    def calculate_structure_bending_rigidity(self, use_defect_correction=True):
        """计算该结构的弯曲刚度"""
        
        # 1. 分析结构
        structure_info = self.analyze_structure_properties()
        
        # 2. 计算有效参数
        effective_params = self.calculate_effective_parameters(structure_info)
        
        # 3. 使用理论方法计算弯曲刚度
        print(f"\\n使用理论方法计算弯曲刚度...")
        
        # 运行标准计算
        theory_results = self.theory_calculator.calculate_bending_rigidity_from_nanotube_series()
        D_2D_pristine = theory_results[0]
        
        # 4. 应用结构修正
        if use_defect_correction:
            # 根据密度偏差和键长变化修正
            defect_factor = effective_params['defect_factor']
            bond_strain = (effective_params['bond_length'] / 1.42e-10 - 1.0)
            
            # 经验修正公式（基于文献中缺陷对弯曲刚度的影响）
            structure_correction = defect_factor * (1.0 - 2.0 * abs(bond_strain))
            
            D_2D_structure = D_2D_pristine * structure_correction
            
            print(f"  理论弯曲刚度 (完美): {D_2D_pristine:.4f} eV")
            print(f"  缺陷修正因子: {structure_correction:.4f}")
            print(f"  结构弯曲刚度: {D_2D_structure:.4f} eV")
        else:
            D_2D_structure = D_2D_pristine
            print(f"  理论弯曲刚度: {D_2D_structure:.4f} eV")
        
        # 5. 计算其他相关性质
        thickness = 3.35e-10  # m
        D_3D = D_2D_structure / (thickness * 1e10)  # eV·Å
        
        # 弯曲模量 (GPa)
        poisson_ratio = 0.16
        E_bending = 12 * D_3D * (1 - poisson_ratio**2) / (thickness * 1e10)**2
        E_bending_GPa = E_bending * 1.602e-19 / (thickness**2) / 1e9
        
        results = {
            'structure_info': structure_info,
            'effective_params': effective_params,
            'D_2D_pristine': D_2D_pristine,
            'D_2D_structure': D_2D_structure,
            'D_3D': D_3D,
            'bending_modulus_GPa': E_bending_GPa,
            'correction_factor': structure_correction if use_defect_correction else 1.0
        }
        
        return results
    
    def plot_structure_analysis(self, results, save_path=None):
        """绘制结构分析结果"""
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(14, 10))
        
        # 1. 结构可视化（原子位置投影）
        coords = self.atoms[:, 2:5]
        ax1.scatter(coords[:, 0], coords[:, 1], s=1, alpha=0.6, c=coords[:, 2], cmap='viridis')
        ax1.set_xlabel('X (Å)')
        ax1.set_ylabel('Y (Å)')
        ax1.set_title('Structure Projection (colored by Z)')
        ax1.set_aspect('equal')
        
        # 2. 与理想值比较
        comparisons = ['Density', 'Bond Length', 'Bending Rigidity']
        ideal_values = [1.0, 1.0, 1.44]  # 归一化值
        structure_values = [
            results['structure_info']['density'] / (4 / (3 * np.sqrt(3) * 1.42**2)),
            results['structure_info']['avg_bond_length'] / 1.42,
            results['D_2D_structure'] / 1.44
        ]
        
        x = np.arange(len(comparisons))
        width = 0.35
        
        ax2.bar(x - width/2, ideal_values, width, label='Ideal', alpha=0.7)
        ax2.bar(x + width/2, structure_values, width, label='This Structure', alpha=0.7)
        ax2.set_xlabel('Properties')
        ax2.set_ylabel('Normalized Values')
        ax2.set_title('Comparison with Ideal Graphene')
        ax2.set_xticks(x)
        ax2.set_xticklabels(comparisons)
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        
        # 3. 弯曲刚度分解
        components = ['Pristine Theory', 'Structure Corrected', 'Literature Value']
        values = [results['D_2D_pristine'], results['D_2D_structure'], 1.44]
        colors = ['blue', 'red', 'green']
        
        bars = ax3.bar(components, values, color=colors, alpha=0.7)
        ax3.set_ylabel('Bending Rigidity (eV)')
        ax3.set_title('Bending Rigidity Analysis')
        ax3.grid(True, alpha=0.3)
        
        # 添加数值标签
        for bar, val in zip(bars, values):
            ax3.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.02,
                    f'{val:.3f}', ha='center', va='bottom', fontweight='bold')
        
        # 4. z坐标分布
        ax4.hist(coords[:, 2], bins=50, alpha=0.7, edgecolor='black')
        ax4.set_xlabel('Z Coordinate (Å)')
        ax4.set_ylabel('Number of Atoms')
        ax4.set_title('Z-direction Distribution')
        ax4.grid(True, alpha=0.3)
        
        # 添加统计信息
        z_mean = np.mean(coords[:, 2])
        z_std = np.std(coords[:, 2])
        ax4.axvline(z_mean, color='red', linestyle='--', label=f'Mean: {z_mean:.3f}')
        ax4.axvline(z_mean + z_std, color='orange', linestyle='--', alpha=0.7, label=f'±1σ: {z_std:.3f}')
        ax4.axvline(z_mean - z_std, color='orange', linestyle='--', alpha=0.7)
        ax4.legend()
        
        plt.tight_layout()
        
        if save_path is None:
            save_path = self.data_file_path.replace('.data', '_bending_analysis.png')
        
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"\\n分析图表已保存: {save_path}")
        plt.show()
        plt.close()


def main():
    """主函数"""
    data_file = "/home/rc/BO/20250612-2/src/testing/bending/orginal_reconstructed_from_xpfc.data"
    
    print("="*80)
    print("将碳纳米管卷曲理论方法应用到具体结构")
    print("="*80)
    
    # 1. 创建计算器
    calculator = StructureBasedBendingCalculator(data_file)
    
    # 2. 计算弯曲刚度
    results = calculator.calculate_structure_bending_rigidity(use_defect_correction=True)
    
    # 3. 绘制分析结果
    calculator.plot_structure_analysis(results)
    
    # 4. 输出总结
    print("\\n" + "="*60)
    print("计算结果总结")
    print("="*60)
    print(f"结构信息:")
    print(f"  原子数: {results['structure_info']['n_atoms']}")
    print(f"  面积: {results['structure_info']['area']:.2f} Å²")
    print(f"  密度: {results['structure_info']['density']:.4f} atoms/Å²")
    print(f"  平均键长: {results['structure_info']['avg_bond_length']:.3f} Å")
    print(f"\\n弯曲刚度结果:")
    print(f"  理论值 (完美石墨烯): {results['D_2D_pristine']:.4f} eV")
    print(f"  结构修正后: {results['D_2D_structure']:.4f} eV")
    print(f"  修正因子: {results['correction_factor']:.4f}")
    print(f"  文献参考值: 1.44 eV")
    print(f"  偏差: {abs(results['D_2D_structure'] - 1.44) / 1.44 * 100:.1f}%")
    print(f"\\n其他性质:")
    print(f"  3D弯曲刚度: {results['D_3D']:.4f} eV·Å")
    print(f"  弯曲模量: {results['bending_modulus_GPa']:.2f} GPa")
    
    return results


if __name__ == "__main__":
    main()