#!/usr/bin/env python3
"""
比较机械性能分析器
对original_reconstructed_from_xpfc.data和graphene_minimized.data进行比较分析
包括拉伸测试和弯曲刚度计算，生成对比图表
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import os
import json
import sys
from typing import Dict, Tuple, List, Optional
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent.parent.parent
sys.path.append(str(project_root))

from testing.tensile.tensile_analysis import TensileAnalyzer
from multiscale_modules.workflow.bending_rigidity_calculator import MultiscaleBendingRigidityCalculator
from multiscale_modules.structure_analysis.structure_sensitive_bending_theory import StructureSensitiveBendingTheory


class ComparativeMechanicalAnalyzer:
    """比较机械性能分析器"""
    
    def __init__(self, sample_dir: str):
        """
        初始化分析器
        
        Args:
            sample_dir: 样本目录路径
        """
        self.sample_dir = sample_dir
        self.results = {}
        
        # 初始化子分析器
        self.tensile_analyzer = TensileAnalyzer(sample_dir)
        self.bending_calculator = MultiscaleBendingRigidityCalculator(sample_dir)
        self.structure_theory = StructureSensitiveBendingTheory()
        
        # 定义要比较的结构文件
        self.structure_files = {
            'xpfc': 'orginal_reconstructed_from_xpfc.data',
            'minimized': 'graphene_minimized.data'
        }
        
    def run_comparative_analysis(self) -> Dict:
        """
        运行完整的比较分析
        
        Returns:
            分析结果字典
        """
        print("\n" + "="*60)
        print("开始比较机械性能分析")
        print("="*60)
        
        results = {}
        
        for structure_key, filename in self.structure_files.items():
            print(f"\n分析结构: {structure_key} ({filename})")
            print("-" * 40)
            
            file_path = os.path.join(self.sample_dir, filename)
            print(f"检查文件路径: {file_path}")
            print(f"sample_dir: {self.sample_dir}")
            print(f"filename: {filename}")
            print(f"文件存在: {os.path.exists(file_path)}")
            
            if not os.path.exists(file_path):
                print(f"警告: 文件不存在 {file_path}")
                # 尝试查找文件的实际位置
                print("尝试在当前目录及子目录中查找文件...")
                import glob
                search_pattern = f"**/{filename}"
                found_files = glob.glob(search_pattern, recursive=True)
                if found_files:
                    print(f"找到文件: {found_files}")
                    file_path = os.path.abspath(found_files[0])
                    print(f"使用文件: {file_path}")
                else:
                    results[structure_key] = self._get_default_results()
                    continue
                
            # 1. 拉伸测试分析
            tensile_results = self._analyze_tensile_properties(structure_key, file_path)
            
            # 2. 弯曲刚度计算
            bending_results = self._analyze_bending_properties(structure_key, file_path)
            
            # 3. 结构分析
            structure_results = self._analyze_structure_properties(file_path)
            
            # 合并结果
            results[structure_key] = {
                'tensile': tensile_results,
                'bending': bending_results,
                'structure': structure_results,
                'file_path': file_path
            }
            
        # 4. 生成比较图表
        self._generate_comparison_plots(results)
        
        # 5. 保存结果
        self._save_comparison_results(results)
        
        self.results = results
        return results
    
    def _analyze_tensile_properties(self, structure_key: str, file_path: str) -> Dict:
        """分析拉伸性能"""
        print(f"  执行拉伸测试分析...")
        
        try:
            # 运行LAMMPS拉伸测试
            tensile_script = self._create_tensile_script(file_path, structure_key)
            tensile_log = self._run_tensile_simulation(tensile_script, structure_key)
            
            if os.path.exists(tensile_log):
                print(f"    拉伸日志文件存在: {tensile_log}")
                try:
                    # 分析结果
                    df = self.tensile_analyzer.extract_lammps_data(tensile_log)
                    print(f"    数据提取结果: DataFrame形状 = {df.shape if df is not None else 'None'}")
                    if df is not None and not df.empty:
                        youngs_modulus, fracture_strength, toughness, fracture_strain, max_stress = \
                            self.tensile_analyzer.calculate_mechanical_properties(df)
                        
                        print(f"    杨氏模量: {youngs_modulus:.2f} GPa")
                        print(f"    断裂强度: {fracture_strength:.2f} GPa")
                        print(f"    韧性: {toughness:.4f} GJ/m³")
                        
                        return {
                            'youngs_modulus': youngs_modulus,
                            'fracture_strength': fracture_strength,
                            'toughness': toughness,
                            'fracture_strain': fracture_strain,
                            'max_stress': max_stress,
                            'stress_strain_data': df,
                            'success': True
                        }
                    else:
                        print(f"    数据提取失败: DataFrame为空或None")
                except Exception as e:
                    print(f"    数据分析失败: {e}")
            else:
                print(f"    拉伸日志文件不存在: {tensile_log}")
        except Exception as e:
            print(f"    拉伸测试失败: {e}")
            
        return self._get_default_tensile_results()
    
    def _analyze_bending_properties(self, structure_key: str, file_path: str) -> Dict:
        """分析弯曲性能"""
        print(f"  执行弯曲刚度计算...")
        
        try:
            # 使用传统弯曲刚度计算器
            traditional_results = self.bending_calculator.calculate_from_structure_file(
                file_path, use_defect_correction=True
            )
            
            # 使用结构敏感理论
            structure_analysis = self._get_structure_analysis(file_path)
            print(f"  结构分析参数: {structure_analysis}")
            
            theory_d2d, theory_details = self.structure_theory.calculate_structure_sensitive_bending(
                structure_analysis
            )
            
            print(f"    传统方法: {traditional_results.get('D_2D_corrected', 0):.4f} eV")
            print(f"    理论方法: {theory_d2d:.4f} eV")
            
            return {
                'traditional_d2d': traditional_results.get('D_2D_corrected', 0),
                'theory_d2d': theory_d2d,
                'traditional_results': traditional_results,
                'theory_details': theory_details,
                'success': True
            }
            
        except Exception as e:
            print(f"    弯曲刚度计算失败: {e}")
            import traceback
            traceback.print_exc()
            
        return {
            'traditional_d2d': 0.0,
            'theory_d2d': 0.0,
            'success': False
        }
    
    def _analyze_structure_properties(self, file_path: str) -> Dict:
        """分析结构性能"""
        try:
            # 使用与bending_calculator相同的方法读取LAMMPS文件
            structure_data = self._read_lammps_structure_simple(file_path)
            
            positions = structure_data['coordinates']
            n_atoms = structure_data['n_atoms']
            box_dims = structure_data['box_dimensions']
            
            # 密度分析
            area = box_dims['Lx'] * box_dims['Ly']
            box_volume = area * box_dims['Lz']
            density = n_atoms / box_volume
            
            # 键长分析
            bond_lengths = self._calculate_bond_lengths(positions)
            avg_bond_length = np.mean(bond_lengths) if len(bond_lengths) > 0 else 1.42
            bond_disorder = np.std(bond_lengths) / avg_bond_length if len(bond_lengths) > 0 else 0.0
            
            # Z方向变化
            z_variation = np.std(positions[:, 2])
            
            return {
                'n_atoms': len(positions),
                'density': density,
                'density_ratio': density / (4 / (3 * np.sqrt(3) * 1.42**2)),  # 相对于理想石墨烯
                'avg_bond_length': avg_bond_length,
                'bond_ratio': avg_bond_length / 1.42,
                'bond_disorder': bond_disorder,
                'z_variation': z_variation,
                'success': True
            }
            
        except Exception as e:
            print(f"    结构分析失败: {e}")
            
        return {
            'n_atoms': 0,
            'density': 0,
            'density_ratio': 1.0,
            'avg_bond_length': 1.42,
            'bond_ratio': 1.0,
            'bond_disorder': 0.0,
            'z_variation': 0.0,
            'success': False
        }
    
    def _read_lammps_structure_simple(self, file_path: str) -> Dict:
        """简单读取LAMMPS结构文件"""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"结构文件不存在: {file_path}")
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
        except UnicodeDecodeError:
            # 如果UTF-8解码失败，尝试使用latin-1编码
            with open(file_path, 'r', encoding='latin-1') as f:
                lines = f.readlines()
        
        # 解析基本信息
        n_atoms = 0
        box_dims = {}
        atom_masses = {}
        atoms = []
        atom_types = []
        
        # 读取原子数
        for line in lines[:10]:
            if 'atoms' in line:
                n_atoms = int(line.split()[0])
                break
        
        # 读取 Masses 段，保留多元素信息
        mass_section = False
        for line in lines:
            stripped = line.strip()
            if stripped.startswith('Masses'):
                mass_section = True
                continue
            if not mass_section:
                continue
            if not stripped:
                continue
            if stripped.startswith('Atoms'):
                break
            parts = stripped.split()
            if len(parts) >= 2:
                try:
                    atom_masses[int(parts[0])] = float(parts[1])
                except ValueError:
                    continue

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
        for i, line in enumerate(lines):
            if line.strip().startswith('Atoms'):
                atom_section = True
                continue
            elif atom_section and line.strip() == '':
                if i + 1 < len(lines) and lines[i + 1].strip() and not lines[i + 1].strip()[0].isdigit():
                    break
                continue
            elif atom_section and len(line.split()) >= 5:
                parts = line.split()
                try:
                    if len(parts) >= 5:
                        atom_type = int(parts[1])
                        x, y, z = map(float, parts[2:5])
                        atoms.append([x, y, z])
                        atom_types.append(atom_type)
                except (ValueError, IndexError):
                    continue
            elif atom_section and 'Velocities' in line:
                break
        
        if len(atoms) == 0:
            raise ValueError(f"未能从文件中读取到原子坐标: {file_path}")
        
        coords_array = np.array(atoms)
        
        return {
            'n_atoms': n_atoms,
            'box_dimensions': box_dims,
            'coordinates': coords_array,
            'atom_types': np.array(atom_types, dtype=int),
            'mass_by_type': atom_masses,
            'file_path': file_path
        }
    
    def _calculate_bond_lengths(self, positions: np.ndarray, cutoff: float = 1.8) -> List[float]:
        """计算键长分布"""
        bond_lengths = []
        n_atoms = len(positions)
        
        for i in range(n_atoms):
            for j in range(i+1, n_atoms):
                dist = np.linalg.norm(positions[i] - positions[j])
                if dist < cutoff:
                    bond_lengths.append(dist)
        
        return bond_lengths
    
    def _create_tensile_script(self, structure_file: str, structure_key: str) -> str:
        """创建拉伸测试LAMMPS脚本"""
        # 查找CH.airebo文件的正确路径
        ch_airebo_path = os.path.join(project_root, 'lammps_scripts', 'CH.airebo')
        if not os.path.exists(ch_airebo_path):
            # 如果不在标准位置，尝试在样本目录中查找
            ch_airebo_path = os.path.join(self.sample_dir, 'CH.airebo')
            if not os.path.exists(ch_airebo_path):
                # 最后尝试在上层目录中查找
                ch_airebo_path = os.path.join(os.path.dirname(self.sample_dir), 'CH.airebo')
        
        script_content = f"""
# 拉伸测试脚本 - {structure_key}
units          metal
dimension      3
boundary       p p p
atom_style     atomic

read_data      {structure_file}

# 定义势函数
pair_style     airebo 3.0 1 1
pair_coeff     * * {ch_airebo_path} C

# 初始化
velocity       all create 300.0 12345
fix            1 all npt temp 300.0 300.0 0.1 iso 0.0 0.0 1.0

# 平衡
thermo         100
run            500

# 拉伸测试设置
unfix          1
fix            1 all npt temp 300.0 300.0 0.1 y 0.0 0.0 1.0 z 0.0 0.0 1.0

# 定义变量
variable       lx0 equal lx
variable       strain equal (lx-${lx0})/${lx0}
variable       stress_xx equal -pxx

# 输出设置 - 确保输出正确的列
thermo_style   custom step v_strain v_stress_xx temp press
thermo         50
thermo_modify  flush yes

# 执行拉伸
fix            2 all deform 1 x erate 2e-6
run            10000

# 输出最终结果
print          "拉伸测试完成 - {structure_key}"
"""
        
        script_path = os.path.join(self.sample_dir, f'tensile_{structure_key}.in')
        with open(script_path, 'w') as f:
            f.write(script_content)
            
        return script_path
    
    def _run_tensile_simulation(self, script_path: str, structure_key: str) -> str:
        """运行拉伸模拟"""
        log_file = os.path.join(self.sample_dir, f'tensile_{structure_key}_stress_strain.log')
        
        # 构建LAMMPS命令
        cmd = f"cd {self.sample_dir} && lmp -in {os.path.basename(script_path)} -log {os.path.basename(log_file)}"
        
        try:
            import subprocess
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=900)
            if result.returncode == 0:
                print(f"    LAMMPS模拟成功完成")
            else:
                print(f"    LAMMPS模拟警告: {result.stderr}")
        except subprocess.TimeoutExpired:
            print(f"    LAMMPS模拟超时")
        except Exception as e:
            print(f"    LAMMPS模拟失败: {e}")
            
        return log_file
    
    def _get_structure_analysis(self, file_path: str) -> Dict:
        """获取用于结构敏感理论的结构分析"""
        structure_props = self._analyze_structure_properties(file_path)
        
        return {
            'density_ratio': structure_props.get('density_ratio', 1.0),
            'bond_ratio': structure_props.get('bond_ratio', 1.0),
            'bond_disorder': structure_props.get('bond_disorder', 0.0),
            'z_variation': structure_props.get('z_variation', 0.0),
            'n_atoms': structure_props.get('n_atoms', 0)
        }
    
    def _generate_comparison_plots(self, results: Dict):
        """生成比较图表"""
        print("\n  生成比较图表...")
        
        # 1. 应力-应变曲线对比图
        self._plot_stress_strain_comparison(results)
        
        # 2. 机械性能对比柱状图
        self._plot_mechanical_properties_comparison(results)
        
        # 3. 结构参数对比图
        self._plot_structure_comparison(results)
    
    def _plot_stress_strain_comparison(self, results: Dict):
        """绘制应力-应变曲线对比图"""
        fig, ax = plt.subplots(figsize=(10, 6))
        
        colors = {'xpfc': '#1f77b4', 'minimized': '#ff7f0e'}
        labels = {'xpfc': 'XPFC重构结构', 'minimized': '能量最小化结构'}
        
        for structure_key, data in results.items():
            if data['tensile']['success'] and 'stress_strain_data' in data['tensile']:
                df = data['tensile']['stress_strain_data']
                ax.plot(df['Strain'], df['Stress_GPa'], 
                       color=colors.get(structure_key, 'gray'),
                       linewidth=2, label=labels.get(structure_key, structure_key),
                       alpha=0.8)
                
                # 标记最大应力点
                max_idx = df['Stress_GPa'].idxmax()
                max_strain = df.loc[max_idx, 'Strain']
                max_stress = df.loc[max_idx, 'Stress_GPa']
                ax.scatter(max_strain, max_stress, 
                          color=colors.get(structure_key, 'gray'),
                          s=100, zorder=5, marker='*')
                ax.annotate(f'断裂点\\n({max_strain:.3f}, {max_stress:.1f})',
                           xy=(max_strain, max_stress),
                           xytext=(10, 10), textcoords='offset points',
                           bbox=dict(boxstyle='round,pad=0.3', 
                                   facecolor=colors.get(structure_key, 'gray'), 
                                   alpha=0.3),
                           fontsize=9)
        
        ax.set_xlabel('应变', fontsize=12)
        ax.set_ylabel('应力 (GPa)', fontsize=12)
        ax.set_title('应力-应变曲线对比', fontsize=14, fontweight='bold')
        ax.legend(fontsize=11)
        ax.grid(True, alpha=0.3)
        
        # 添加性能数据文本框
        textstr = ''
        for structure_key, data in results.items():
            if data['tensile']['success']:
                textstr += f"{labels.get(structure_key, structure_key)}:\n"
                textstr += f"  杨氏模量: {data['tensile']['youngs_modulus']:.1f} GPa\n"
                textstr += f"  韧性: {data['tensile']['toughness']:.3f} GJ/m³\n\n"
        
        props = dict(boxstyle='round', facecolor='wheat', alpha=0.8)
        ax.text(0.02, 0.98, textstr, transform=ax.transAxes, fontsize=10,
                verticalalignment='top', bbox=props)
        
        plt.tight_layout()
        plt.savefig(os.path.join(self.sample_dir, 'stress_strain_comparison.png'), 
                    dpi=300, bbox_inches='tight')
        plt.close()
    
    def _plot_mechanical_properties_comparison(self, results: Dict):
        """绘制机械性能对比柱状图"""
        fig, axes = plt.subplots(2, 2, figsize=(12, 10))
        
        properties = {
            'youngs_modulus': ('杨氏模量 (GPa)', 'tensile'),
            'toughness': ('韧性 (GJ/m³)', 'tensile'),
            'traditional_d2d': ('传统弯曲刚度 (eV)', 'bending'),
            'theory_d2d': ('理论弯曲刚度 (eV)', 'bending')
        }
        
        colors = ['#1f77b4', '#ff7f0e']
        labels = ['XPFC重构', '能量最小化']
        
        for idx, (prop_key, (prop_label, data_type)) in enumerate(properties.items()):
            ax = axes[idx // 2, idx % 2]
            
            values = []
            for structure_key in ['xpfc', 'minimized']:
                if structure_key in results and results[structure_key][data_type]['success']:
                    values.append(results[structure_key][data_type].get(prop_key, 0))
                else:
                    values.append(0)
            
            bars = ax.bar(labels, values, color=colors, alpha=0.7, edgecolor='black')
            
            # 添加数值标签
            for bar, value in zip(bars, values):
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height + height*0.01,
                       f'{value:.3f}', ha='center', va='bottom', fontweight='bold')
            
            ax.set_ylabel(prop_label, fontsize=11)
            ax.set_title(prop_label, fontsize=12, fontweight='bold')
            ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(os.path.join(self.sample_dir, 'mechanical_properties_comparison.png'),
                    dpi=300, bbox_inches='tight')
        plt.close()
    
    def _plot_structure_comparison(self, results: Dict):
        """绘制结构参数对比图"""
        fig, axes = plt.subplots(2, 2, figsize=(12, 8))
        
        structure_props = {
            'density_ratio': '密度比',
            'bond_ratio': '键长比',
            'bond_disorder': '键长无序度',
            'z_variation': 'Z方向变化 (Å)'
        }
        
        colors = ['#1f77b4', '#ff7f0e']
        labels = ['XPFC重构', '能量最小化']
        
        for idx, (prop_key, prop_label) in enumerate(structure_props.items()):
            ax = axes[idx // 2, idx % 2]
            
            values = []
            for structure_key in ['xpfc', 'minimized']:
                if structure_key in results and results[structure_key]['structure']['success']:
                    values.append(results[structure_key]['structure'].get(prop_key, 0))
                else:
                    values.append(0)
            
            bars = ax.bar(labels, values, color=colors, alpha=0.7, edgecolor='black')
            
            # 添加数值标签
            for bar, value in zip(bars, values):
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height + height*0.01,
                       f'{value:.4f}', ha='center', va='bottom', fontweight='bold')
            
            ax.set_ylabel(prop_label, fontsize=11)
            ax.set_title(prop_label, fontsize=12, fontweight='bold')
            ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(os.path.join(self.sample_dir, 'structure_comparison.png'),
                    dpi=300, bbox_inches='tight')
        plt.close()
    
    def _save_comparison_results(self, results: Dict):
        """保存比较结果"""
        # 处理不可序列化的数据
        serializable_results = {}
        
        for structure_key, data in results.items():
            serializable_data = {}
            
            for category, category_data in data.items():
                if category == 'file_path':
                    serializable_data[category] = category_data
                    continue
                    
                serializable_category = {}
                for key, value in category_data.items():
                    if isinstance(value, (pd.DataFrame, np.ndarray)):
                        continue  # 跳过不可序列化的数据
                    elif isinstance(value, dict):
                        # 递归处理嵌套字典
                        serializable_value = {}
                        for k, v in value.items():
                            if not isinstance(v, (pd.DataFrame, np.ndarray)):
                                serializable_value[k] = float(v) if isinstance(v, np.floating) else v
                        serializable_category[key] = serializable_value
                    else:
                        serializable_category[key] = float(value) if isinstance(value, np.floating) else value
                        
                serializable_data[category] = serializable_category
            
            serializable_results[structure_key] = serializable_data
        
        # 保存到JSON文件
        with open(os.path.join(self.sample_dir, 'comparative_analysis_results.json'), 'w') as f:
            json.dump(serializable_results, f, indent=2)
            
        print(f"  比较分析结果已保存到: {self.sample_dir}/comparative_analysis_results.json")
    
    def _get_default_results(self) -> Dict:
        """获取默认结果"""
        return {
            'tensile': self._get_default_tensile_results(),
            'bending': {'traditional_d2d': 0.0, 'theory_d2d': 0.0, 'success': False},
            'structure': {'density_ratio': 1.0, 'bond_ratio': 1.0, 'bond_disorder': 0.0, 'z_variation': 0.0, 'success': False},
            'file_path': None
        }
    
    def _get_default_tensile_results(self) -> Dict:
        """获取默认拉伸结果"""
        return {
            'youngs_modulus': 0.0,
            'fracture_strength': 0.0,
            'toughness': 0.0,
            'fracture_strain': 0.0,
            'max_stress': 0.0,
            'success': False
        }
    
    def get_summary(self) -> Dict:
        """获取分析摘要"""
        if not self.results:
            return {}
            
        summary = {
            'comparison_summary': {},
            'primary_metrics': {}
        }
        
        # 选择主要指标（优先XPFC重构结构）
        primary_structure = 'xpfc' if 'xpfc' in self.results else 'minimized'
        
        if primary_structure in self.results:
            primary_data = self.results[primary_structure]
            summary['primary_metrics'] = {
                'primary_youngs_modulus': primary_data['tensile'].get('youngs_modulus', 0.0),
                'primary_bending_rigidity': primary_data['bending'].get('theory_d2d', 0.0),
                'primary_toughness': primary_data['tensile'].get('toughness', 0.0),
                'structure_quality': 1.0 - primary_data['structure'].get('bond_disorder', 0.0)
            }
        
        # 比较摘要
        for metric in ['youngs_modulus', 'toughness']:
            xpfc_val = self.results.get('xpfc', {}).get('tensile', {}).get(metric, 0)
            min_val = self.results.get('minimized', {}).get('tensile', {}).get(metric, 0)
            
            if xpfc_val > 0 and min_val > 0:
                summary['comparison_summary'][f'{metric}_ratio'] = xpfc_val / min_val
            
        return summary


def run_comparative_analysis_example():
    """运行比较分析示例"""
    # 示例：使用项目中的一个样本目录
    sample_dir = "/home/rc/BO/20250612-2/src/multiscale_modules/workflow/optimization_results_20250624_161331/sample_0"
    
    if not os.path.exists(sample_dir):
        print(f"示例目录不存在: {sample_dir}")
        return
    
    analyzer = ComparativeMechanicalAnalyzer(sample_dir)
    results = analyzer.run_comparative_analysis()
    summary = analyzer.get_summary()
    
    print("\n比较分析完成!")
    print(f"结果保存在: {sample_dir}")
    
    return results, summary


if __name__ == "__main__":
    run_comparative_analysis_example()
