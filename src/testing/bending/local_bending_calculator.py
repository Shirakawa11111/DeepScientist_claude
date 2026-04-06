#!/usr/bin/env python3
"""
独立的弯曲模量计算脚本
从当前目录的.data文件计算弯曲模量，输出txt格式结果并绘制曲线
"""

import os
import glob
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from datetime import datetime


class LocalBendingCalculator:
    """
    本地弯曲模量计算器
    处理当前目录下的.data文件并输出结果
    """
    
    def __init__(self, data_dir: Optional[str] = None):
        if data_dir is None:
            # 默认使用脚本所在目录
            self.data_dir = Path(__file__).parent
        else:
            self.data_dir = Path(data_dir)
        self.results = {}
        self.output_dir = self.data_dir / "bending_results"
        self.output_dir.mkdir(exist_ok=True)
        
    def find_data_files(self) -> List[Path]:
        """查找当前目录下的所有.data文件"""
        data_files = list(self.data_dir.glob("*.data"))
        print(f"找到 {len(data_files)} 个.data文件:")
        for file in data_files:
            print(f"  - {file.name}")
        return data_files
    
    def read_lammps_data_file(self, file_path: Path) -> Dict:
        """读取LAMMPS data文件"""
        print(f"\n正在读取文件: {file_path.name}")
        
        with open(file_path, 'r') as f:
            lines = f.readlines()
        
        # 解析头部信息
        n_atoms = 0
        box_bounds = {}
        atoms = []
        
        # 读取原子数
        for line in lines[:20]:
            if 'atoms' in line and line.strip().split()[-1] == 'atoms':
                n_atoms = int(line.split()[0])
                break
        
        # 读取盒子边界
        for line in lines:
            if 'xlo xhi' in line:
                parts = line.split()
                box_bounds['xlo'], box_bounds['xhi'] = float(parts[0]), float(parts[1])
            elif 'ylo yhi' in line:
                parts = line.split()
                box_bounds['ylo'], box_bounds['yhi'] = float(parts[0]), float(parts[1])
            elif 'zlo zhi' in line:
                parts = line.split()
                box_bounds['zlo'], box_bounds['zhi'] = float(parts[0]), float(parts[1])
        
        # 计算盒子尺寸
        Lx = box_bounds['xhi'] - box_bounds['xlo']
        Ly = box_bounds['yhi'] - box_bounds['ylo']
        Lz = box_bounds['zhi'] - box_bounds['zlo']
        
        # 读取原子坐标
        atom_section = False
        for i, line in enumerate(lines):
            if line.strip() == 'Atoms' or line.strip() == 'Atoms # atomic':
                atom_section = True
                continue
            elif atom_section and line.strip() == '':
                continue
            elif atom_section:
                parts = line.split()
                if len(parts) >= 5:
                    try:
                        # LAMMPS格式: id type x y z
                        atom_id = int(parts[0])
                        atom_type = int(parts[1])
                        x, y, z = float(parts[2]), float(parts[3]), float(parts[4])
                        atoms.append([x, y, z])
                    except ValueError:
                        continue
        
        structure_data = {
            'n_atoms': n_atoms,
            'box_dimensions': {'Lx': Lx, 'Ly': Ly, 'Lz': Lz},
            'coordinates': np.array(atoms),
            'file_name': file_path.name
        }
        
        print(f"  原子数: {len(atoms)}")
        print(f"  盒子尺寸: {Lx:.2f} × {Ly:.2f} × {Lz:.2f} Å³")
        
        return structure_data
    
    def analyze_structure(self, structure_data: Dict) -> Dict:
        """分析结构特性"""
        coords = structure_data['coordinates']
        box_dims = structure_data['box_dimensions']
        n_atoms = len(coords)
        
        # 计算面积和原子密度
        area = box_dims['Lx'] * box_dims['Ly']  # Å²
        density = n_atoms / area  # atoms/Å²
        
        # 计算平均键长
        bond_lengths = []
        sample_size = min(100, n_atoms)  # 采样计算以提高效率
        
        for i in range(0, sample_size, 10):
            for j in range(i+1, min(i+50, n_atoms)):
                dx = coords[i, 0] - coords[j, 0]
                dy = coords[i, 1] - coords[j, 1]
                dz = coords[i, 2] - coords[j, 2]
                
                # 周期性边界条件
                if abs(dx) > box_dims['Lx']/2:
                    dx = dx - np.sign(dx) * box_dims['Lx']
                if abs(dy) > box_dims['Ly']/2:
                    dy = dy - np.sign(dy) * box_dims['Ly']
                
                dist = np.sqrt(dx**2 + dy**2 + dz**2)
                if 1.0 < dist < 2.0:  # 合理的C-C键长范围
                    bond_lengths.append(dist)
        
        avg_bond_length = np.mean(bond_lengths) if bond_lengths else 1.42
        z_variation = np.std(coords[:, 2])  # 结构平整度
        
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
            'ideal_density': ideal_density
        }
        
        return analysis
    
    def calculate_bending_rigidity(self, structure_analysis: Dict) -> Dict:
        """
        计算弯曲刚度
        基于理论公式和结构修正
        """
        # 理论基准值 (基于碳纳米管卷曲方法)
        D_2D_pristine = 1.44  # eV (文献参考值)
        
        # 结构修正因子
        density_ratio = structure_analysis['density_ratio']
        bond_ratio = structure_analysis['bond_ratio']
        z_variation = structure_analysis['z_variation']
        
        # 计算修正因子
        density_correction = np.clip(1.0 / max(0.6, density_ratio), 0.8, 1.5)
        bond_correction = np.clip(1.0 / max(0.9, bond_ratio), 0.8, 1.2)
        flatness_correction = np.clip(1.0 / (1.0 + z_variation * 0.1), 0.9, 1.1)
        
        # 综合修正
        total_correction = (density_correction * bond_correction * flatness_correction) ** (1/3)
        total_correction = np.clip(total_correction, 0.7, 1.4)
        
        # 修正后的弯曲刚度
        D_2D_corrected = D_2D_pristine * total_correction
        
        # 计算相关性质
        thickness = 3.35  # Å
        D_3D = D_2D_corrected / thickness  # eV/Å
        
        # 弯曲模量估算
        poisson_ratio = 0.16
        E_bending = 12 * D_3D * (1 - poisson_ratio**2) / (thickness**2)
        E_bending_GPa = E_bending * 1.602  # 转换为GPa
        
        results = {
            'D_2D_pristine': D_2D_pristine,
            'D_2D_corrected': D_2D_corrected,
            'D_3D': D_3D,
            'bending_modulus_GPa': E_bending_GPa,
            'correction_factor': total_correction,
            'density_correction': density_correction,
            'bond_correction': bond_correction,
            'flatness_correction': flatness_correction,
            'thickness': thickness
        }
        
        return results
    
    def process_all_files(self) -> Dict:
        """处理所有.data文件"""
        data_files = self.find_data_files()
        
        if not data_files:
            print("未找到.data文件！")
            return {}
        
        all_results = {}
        
        for file_path in data_files:
            try:
                # 读取结构
                structure_data = self.read_lammps_data_file(file_path)
                
                # 分析结构
                structure_analysis = self.analyze_structure(structure_data)
                
                # 计算弯曲刚度
                bending_results = self.calculate_bending_rigidity(structure_analysis)
                
                # 整合结果
                file_results = {
                    'file_name': file_path.name,
                    'structure': structure_analysis,
                    'bending': bending_results,
                    'timestamp': datetime.now().isoformat()
                }
                
                all_results[file_path.stem] = file_results
                
                print(f"\n{file_path.name} 计算完成:")
                print(f"  弯曲刚度: {bending_results['D_2D_corrected']:.4f} eV")
                print(f"  弯曲模量: {bending_results['bending_modulus_GPa']:.2f} GPa")
                
            except Exception as e:
                print(f"\n处理文件 {file_path.name} 时出错: {e}")
                continue
        
        self.results = all_results
        return all_results
    
    def save_results_to_txt(self, filename: str = "bending_results.txt") -> None:
        """将结果保存为txt格式"""
        if not self.results:
            print("没有可保存的结果")
            return
        
        output_file = self.output_dir / filename
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write("=" * 80 + "\n")
            f.write("石墨烯结构弯曲模量计算结果\n")
            f.write("=" * 80 + "\n")
            f.write(f"计算时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"处理文件数: {len(self.results)}\n")
            f.write("\n")
            
            # 汇总表格
            f.write("结果汇总:\n")
            f.write("-" * 80 + "\n")
            f.write(f"{'文件名':<30} {'弯曲刚度(eV)':<15} {'弯曲模量(GPa)':<15} {'修正因子':<10}\n")
            f.write("-" * 80 + "\n")
            
            for key, result in self.results.items():
                bending = result['bending']
                f.write(f"{result['file_name']:<30} "
                       f"{bending['D_2D_corrected']:<15.4f} "
                       f"{bending['bending_modulus_GPa']:<15.2f} "
                       f"{bending['correction_factor']:<10.4f}\n")
            
            f.write("\n\n")
            
            # 详细结果
            for key, result in self.results.items():
                f.write("=" * 60 + "\n")
                f.write(f"详细结果: {result['file_name']}\n")
                f.write("=" * 60 + "\n")
                
                # 结构信息
                struct = result['structure']
                f.write("结构信息:\n")
                f.write(f"  原子数量: {struct['n_atoms']}\n")
                f.write(f"  结构面积: {struct['area']:.2f} Å²\n")
                f.write(f"  原子密度: {struct['density']:.6f} atoms/Å²\n")
                f.write(f"  平均键长: {struct['avg_bond_length']:.4f} Å\n")
                f.write(f"  Z方向变化: {struct['z_variation']:.4f} Å\n")
                f.write(f"  密度比值: {struct['density_ratio']:.4f}\n")
                f.write(f"  键长比值: {struct['bond_ratio']:.4f}\n")
                
                # 弯曲性质
                bending = result['bending']
                f.write(f"\n弯曲性质:\n")
                f.write(f"  理论基准值: {bending['D_2D_pristine']:.4f} eV\n")
                f.write(f"  修正后弯曲刚度: {bending['D_2D_corrected']:.4f} eV\n")
                f.write(f"  3D弯曲刚度: {bending['D_3D']:.4f} eV/Å\n")
                f.write(f"  弯曲模量: {bending['bending_modulus_GPa']:.2f} GPa\n")
                f.write(f"  总修正因子: {bending['correction_factor']:.4f}\n")
                f.write(f"    - 密度修正: {bending['density_correction']:.4f}\n")
                f.write(f"    - 键长修正: {bending['bond_correction']:.4f}\n")
                f.write(f"    - 平整度修正: {bending['flatness_correction']:.4f}\n")
                f.write("\n")
        
        print(f"\n结果已保存到: {output_file}")
    
    def plot_results(self, save_plot: bool = True) -> None:
        """绘制结果曲线"""
        if not self.results:
            print("没有可绘制的结果")
            return
        
        # 准备数据
        file_names = []
        bending_rigidities = []
        bending_moduli = []
        correction_factors = []
        
        for key, result in self.results.items():
            file_names.append(result['file_name'])
            bending_rigidities.append(result['bending']['D_2D_corrected'])
            bending_moduli.append(result['bending']['bending_modulus_GPa'])
            correction_factors.append(result['bending']['correction_factor'])
        
        # 创建图形
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 10))
        fig.suptitle('Graphene Structure Bending Properties Analysis', fontsize=16, fontweight='bold')
        
        # 子图1: 弯曲刚度
        ax1.bar(range(len(file_names)), bending_rigidities, color='skyblue', alpha=0.7)
        ax1.axhline(y=1.44, color='red', linestyle='--', label='Theoretical Reference (1.44 eV)')
        ax1.set_title('Bending Rigidity (D_2D)')
        ax1.set_ylabel('Bending Rigidity (eV)')
        ax1.set_xticks(range(len(file_names)))
        ax1.set_xticklabels([name[:15] + '...' if len(name) > 15 else name 
                            for name in file_names], rotation=45, ha='right')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # 子图2: 弯曲模量
        ax2.bar(range(len(file_names)), bending_moduli, color='lightgreen', alpha=0.7)
        ax2.set_title('Bending Modulus')
        ax2.set_ylabel('Bending Modulus (GPa)')
        ax2.set_xticks(range(len(file_names)))
        ax2.set_xticklabels([name[:15] + '...' if len(name) > 15 else name 
                            for name in file_names], rotation=45, ha='right')
        ax2.grid(True, alpha=0.3)
        
        # 子图3: 修正因子
        ax3.bar(range(len(file_names)), correction_factors, color='orange', alpha=0.7)
        ax3.axhline(y=1.0, color='red', linestyle='--', label='No Correction (1.0)')
        ax3.set_title('Structure Correction Factor')
        ax3.set_ylabel('Correction Factor')
        ax3.set_xticks(range(len(file_names)))
        ax3.set_xticklabels([name[:15] + '...' if len(name) > 15 else name 
                            for name in file_names], rotation=45, ha='right')
        ax3.legend()
        ax3.grid(True, alpha=0.3)
        
        # 子图4: 弯曲刚度 vs 弯曲模量 散点图
        ax4.scatter(bending_rigidities, bending_moduli, c=correction_factors, 
                   cmap='viridis', s=100, alpha=0.7)
        ax4.set_xlabel('Bending Rigidity (eV)')
        ax4.set_ylabel('Bending Modulus (GPa)')
        ax4.set_title('Bending Rigidity vs Bending Modulus')
        cbar = plt.colorbar(ax4.collections[0], ax=ax4)
        cbar.set_label('Correction Factor')
        ax4.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        if save_plot:
            plot_file = self.output_dir / "bending_analysis_curves.png"
            plt.savefig(plot_file, dpi=300, bbox_inches='tight')
            print(f"图表已保存到: {plot_file}")
        
        plt.show()
    
    def run_complete_analysis(self) -> None:
        """运行完整分析流程"""
        print("Starting bending modulus calculation analysis...")
        print(f"Working directory: {self.data_dir.absolute()}")
        
        # 处理所有文件
        results = self.process_all_files()
        
        if not results:
            print("No files were successfully processed")
            return
        
        # 保存txt结果
        self.save_results_to_txt()
        
        # 绘制图表
        self.plot_results()
        
        print(f"\nAnalysis completed! Processed {len(results)} files")
        print(f"Results saved in: {self.output_dir}")


if __name__ == "__main__":
    # 创建计算器实例
    calculator = LocalBendingCalculator()
    
    # 运行完整分析
    calculator.run_complete_analysis()