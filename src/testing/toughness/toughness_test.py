#!/usr/bin/env python3
"""
石墨烯韧性测试脚本
接受 graphene_minimized.data 文件，通过拉伸测试计算韧性
韧性定义为应力-应变曲线从零应变到最大应力点的积分面积
"""

import os
import sys
import json
import shutil
import argparse
import subprocess
import tempfile
from pathlib import Path
from typing import Dict, Optional
import numpy as np

# 添加拉伸测试模块路径
sys.path.append(str(Path(__file__).parent.parent / "tensile"))
from tensile_analysis import TensileAnalyzer


class ToughnessTest:
    """石墨烯韧性测试执行器"""
    
    def __init__(self, lammps_executable: str = "lmp"):
        self.lammps_executable = lammps_executable
        self.required_files = [
            "CH.airebo"  # AIREBO势文件
        ]
        
    def prepare_workspace(self, structure_file: str, output_dir: str) -> str:
        """准备工作空间"""
        workspace = Path(output_dir).resolve()
        workspace.mkdir(parents=True, exist_ok=True)
        
        # 复制结构文件
        structure_path = Path(structure_file).resolve()
        if not structure_path.exists():
            raise FileNotFoundError(f"结构文件不存在: {structure_file}")
        
        target_structure = workspace / "graphene_minimized.data"
        if structure_path != target_structure:
            shutil.copy2(structure_path, target_structure)
        
        # 复制必需的势文件
        tensile_dir = Path(__file__).parent.parent / "tensile"
        for required_file in self.required_files:
            source_file = tensile_dir / required_file
            if source_file.exists():
                shutil.copy2(source_file, workspace / required_file)
            else:
                print(f"警告: 缺少必需文件 {required_file}")
        
        return str(workspace)
    
    def create_lammps_input(self, workspace: str, structure_file: str) -> str:
        """创建专门用于韧性测试的LAMMPS输入脚本"""
        structure_path = Path(structure_file).name
        
        # 韧性测试需要更细致的应变控制和更多数据点
        lammps_script = f"""# 石墨烯韧性测试 - 高精度拉伸测试
# 专门用于韧性计算的LAMMPS输入文件

# ----------- 1. 基本参数设置 -----------
log graphene_toughness.lammps
units           metal
dimension       3
boundary        p p p
neighbor        0.3 bin
neigh_modify    delay 0
timestep        0.001

# ----------- 2. 导入数据文件 -----------
read_data       {structure_path}

# ----------- 3. 势函数设置 -----------
pair_style      airebo 3.0 0 0
pair_coeff      * * CH.airebo C

# ----------- 4. 获取系统尺寸信息 -----------
variable        lx0 equal lx
variable        ly0 equal ly
variable        lz0 equal lz

# 定义边界区域 (固定两端 5 Å)
variable        left_boundary equal 5.0
variable        right_boundary equal ${{lx0}}-5.0

region          left block INF ${{left_boundary}} INF INF INF INF units box
region          right block ${{right_boundary}} INF INF INF INF INF units box
group           left region left
group           right region right
group           boundary union left right
group           mobile subtract all boundary

# ----------- 5. 能量最小化 -----------
min_style       cg
minimize        1e-10 1e-10 5000 5000

# ----------- 6. 计算设置 -----------
compute         stress_atoms mobile stress/atom NULL
compute         stress_sum mobile reduce sum c_stress_atoms[1] c_stress_atoms[2] c_stress_atoms[3]

# 有效体积计算 (考虑石墨烯厚度)
variable        effective_lx equal ${{lx0}}-10.0  # 减去两端固定区域
variable        thickness equal 3.35  # 石墨烯厚度 (Å)
variable        volume equal v_effective_lx*ly*v_thickness

# 应力计算 (单位: GPa)
variable        stress_xx equal c_stress_sum[1]/(v_volume*160.2176)  # eV/Å³ to GPa conversion
variable        strain equal (lx-v_lx0)/v_lx0

# ----------- 7. 结构弛豫 -----------
fix             fix_boundary boundary setforce 0 0 0
fix             thermostat all nvt temp 5 5 0.01
thermo          1000
thermo_modify   lost ignore
run             10000
unfix           thermostat
reset_timestep  0

# ----------- 8. 韧性测试 (较慢的应变率和更多数据点) -----------
thermo_style    custom step v_strain v_stress_xx temp lx ly lz
thermo          200  # 更频繁的输出以获得更多数据点
thermo_modify   flush yes
log             graphene_tensile_stress_strain.log

fix             thermostat all nvt temp 5 5 0.01
# 使用较慢的应变率以获得更精确的韧性值
fix             deform all deform 200 x erate 0.0001 remap x
dump            trajectory all custom 2000 graphene_toughness.lammpstrj id type x y z
dump_modify     trajectory sort id

# 运行到断裂或达到最大应变
run             1000000

# ----------- 9. 保存结果 -----------
write_data      graphene_toughness_final.data
"""
        
        input_file = os.path.join(workspace, "toughness_test.in")
        with open(input_file, 'w') as f:
            f.write(lammps_script)
        
        return input_file
    
    def run_lammps(self, input_file: str, workspace: str) -> bool:
        """运行LAMMPS计算"""
        try:
            cmd = [self.lammps_executable, "-in", os.path.basename(input_file)]
            
            result = subprocess.run(
                cmd,
                cwd=workspace,
                capture_output=True,
                text=True,
                timeout=7200  # 2小时超时，韧性测试需要更长时间
            )
            
            if result.returncode != 0:
                print(f"LAMMPS运行失败:")
                print(f"stdout: {result.stdout}")
                print(f"stderr: {result.stderr}")
                return False
            
            # 检查关键输出文件是否存在
            log_file = os.path.join(workspace, "graphene_tensile_stress_strain.log")
            if not os.path.exists(log_file):
                print(f"未生成应力-应变日志文件: {log_file}")
                return False
            
            print("LAMMPS韧性测试计算成功完成")
            return True
            
        except subprocess.TimeoutExpired:
            print("LAMMPS韧性测试计算超时")
            return False
        except Exception as e:
            print(f"LAMMPS运行异常: {e}")
            return False
    
    def calculate_toughness_detailed(self, workspace: str) -> Dict:
        """详细分析韧性"""
        try:
            # 使用现有的拉伸分析器
            analyzer = TensileAnalyzer(workspace)
            
            # 直接读取LAMMPS数据
            log_file = os.path.join(workspace, "graphene_tensile_stress_strain.log")
            df = analyzer.extract_lammps_data(log_file)
            
            if df.empty:
                raise ValueError("无法从日志文件中提取数据")
            
            # 计算基本机械性能
            youngs_modulus, fracture_strength, basic_toughness = analyzer.calculate_mechanical_properties(df)
            
            # 详细韧性分析
            toughness_analysis = self._detailed_toughness_calculation(df)
            
            # 合并结果
            results = {
                "youngs_modulus": youngs_modulus,  # GPa
                "fracture_strength": fracture_strength,  # GPa
                "toughness": basic_toughness,  # GJ/m³ (主要韧性值)
                "max_strain": df['Strain'].max(),
                "data_points": len(df),
                
                # 详细韧性分析
                "toughness_analysis": toughness_analysis,
                
                # 其他有用指标
                "elastic_toughness": toughness_analysis["elastic_toughness"],
                "plastic_toughness": toughness_analysis["plastic_toughness"], 
                "total_energy_density": toughness_analysis["total_energy_density"],
                "fracture_work": toughness_analysis["fracture_work"]
            }
            
            return results
            
        except Exception as e:
            print(f"韧性分析失败: {e}")
            return {
                "toughness": 0.0,
                "youngs_modulus": 0.0,
                "fracture_strength": 0.0,
                "max_strain": 0.0,
                "error": str(e)
            }
    
    def _detailed_toughness_calculation(self, df) -> Dict:
        """详细的韧性计算分析"""
        strain = df['Strain'].values
        stress = df['Stress_GPa'].values
        
        # 找到最大应力点
        max_stress_idx = np.argmax(stress)
        max_stress_strain = strain[max_stress_idx]
        
        # 1. 弹性韧性 (应变 0 到 0.02)
        elastic_mask = (strain >= 0) & (strain <= 0.02)
        if np.sum(elastic_mask) > 1:
            elastic_toughness = np.trapz(stress[elastic_mask], strain[elastic_mask])
        else:
            elastic_toughness = 0.0
        
        # 2. 塑性韧性 (应变 0.02 到最大应力点)
        plastic_mask = (strain > 0.02) & (strain <= max_stress_strain)
        if np.sum(plastic_mask) > 1:
            plastic_toughness = np.trapz(stress[plastic_mask], strain[plastic_mask])
        else:
            plastic_toughness = 0.0
        
        # 3. 总韧性 (应变 0 到最大应力点)
        total_mask = (strain >= 0) & (strain <= max_stress_strain)
        total_toughness = np.trapz(stress[total_mask], strain[total_mask])
        
        # 4. 断裂功 (整个应力-应变曲线下的面积)
        fracture_work = np.trapz(stress, strain)
        
        # 5. 能量密度 (转换为标准单位)
        # GPa * strain = GJ/m³
        total_energy_density = total_toughness
        
        # 6. 韧性指标分析
        elastic_ratio = elastic_toughness / total_toughness if total_toughness > 0 else 0
        plastic_ratio = plastic_toughness / total_toughness if total_toughness > 0 else 0
        
        return {
            "elastic_toughness": elastic_toughness,  # GJ/m³
            "plastic_toughness": plastic_toughness,  # GJ/m³
            "total_toughness": total_toughness,      # GJ/m³
            "fracture_work": fracture_work,          # GJ/m³
            "total_energy_density": total_energy_density,  # GJ/m³
            "elastic_ratio": elastic_ratio,
            "plastic_ratio": plastic_ratio,
            "max_stress_strain": max_stress_strain,
            "toughness_mechanism": self._classify_toughness_mechanism(elastic_ratio, plastic_ratio)
        }
    
    def _classify_toughness_mechanism(self, elastic_ratio: float, plastic_ratio: float) -> str:
        """分类韧性机制"""
        if elastic_ratio > 0.7:
            return "elastic_dominated"
        elif plastic_ratio > 0.7:
            return "plastic_dominated"
        elif elastic_ratio > 0.4 and plastic_ratio > 0.3:
            return "balanced"
        else:
            return "brittle"
    
    def run_test(self, structure_file: str, output_dir: str) -> Dict:
        """运行完整的韧性测试"""
        print(f"开始韧性测试: {structure_file}")
        
        try:
            # 1. 准备工作空间
            workspace = self.prepare_workspace(structure_file, output_dir)
            print(f"工作空间: {workspace}")
            
            # 2. 创建LAMMPS输入文件
            input_file = self.create_lammps_input(workspace, structure_file)
            print(f"LAMMPS输入文件: {input_file}")
            
            # 3. 运行LAMMPS
            print("运行LAMMPS韧性测试计算...")
            if not self.run_lammps(input_file, workspace):
                return {"status": "failed", "error": "LAMMPS计算失败"}
            
            # 4. 分析韧性
            print("分析韧性结果...")
            results = self.calculate_toughness_detailed(workspace)
            results["status"] = "success"
            results["workspace"] = workspace
            
            # 5. 保存结果
            result_file = os.path.join(workspace, "toughness_results.json")
            with open(result_file, 'w') as f:
                json.dump(results, f, indent=2, default=self._json_serializer)
            
            print(f"韧性测试完成!")
            print(f"  总韧性: {results['toughness']:.4f} GJ/m³")
            print(f"  弹性韧性: {results['elastic_toughness']:.4f} GJ/m³")
            print(f"  塑性韧性: {results['plastic_toughness']:.4f} GJ/m³")
            print(f"  断裂功: {results['fracture_work']:.4f} GJ/m³")
            print(f"  韧性机制: {results['toughness_analysis']['toughness_mechanism']}")
            
            return results
            
        except Exception as e:
            print(f"韧性测试失败: {e}")
            return {"status": "failed", "error": str(e)}
    
    def _json_serializer(self, obj):
        """JSON序列化辅助函数"""
        if isinstance(obj, np.ndarray):
            return obj.tolist()
        elif isinstance(obj, np.number):
            return float(obj)
        return str(obj)


def main():
    parser = argparse.ArgumentParser(description="石墨烯韧性测试")
    parser.add_argument("structure_file", help="输入结构文件 (graphene_minimized.data)")
    parser.add_argument("--output", "-o", default="./toughness_output", 
                       help="输出目录 (默认: ./toughness_output)")
    parser.add_argument("--lammps", default="lmp", 
                       help="LAMMPS可执行文件 (默认: lmp)")
    
    args = parser.parse_args()
    
    # 检查LAMMPS可执行文件
    try:
        subprocess.run([args.lammps, "--help"], capture_output=True, timeout=10)
    except (subprocess.TimeoutExpired, FileNotFoundError):
        print(f"错误: 无法找到LAMMPS可执行文件 '{args.lammps}'")
        print("请确保LAMMPS已正确安装并在PATH中")
        sys.exit(1)
    
    # 检查结构文件是否存在
    if not os.path.exists(args.structure_file):
        print(f"错误: 结构文件不存在 '{args.structure_file}'")
        sys.exit(1)
    
    # 运行测试
    tester = ToughnessTest(args.lammps)
    results = tester.run_test(args.structure_file, args.output)
    
    if results.get("status") == "success":
        print("\\n韧性测试成功完成!")
        
        # 打印主要结果
        print("\\n=== 韧性测试结果摘要 ===")
        print(f"总韧性: {results['toughness']:.4f} GJ/m³")
        print(f"弹性韧性: {results['elastic_toughness']:.4f} GJ/m³")
        print(f"塑性韧性: {results['plastic_toughness']:.4f} GJ/m³")
        print(f"断裂功: {results['fracture_work']:.4f} GJ/m³")
        
        analysis = results.get('toughness_analysis', {})
        print(f"韧性机制: {analysis.get('toughness_mechanism', 'unknown')}")
        print(f"弹性贡献比: {analysis.get('elastic_ratio', 0):.1%}")
        print(f"塑性贡献比: {analysis.get('plastic_ratio', 0):.1%}")
        
        sys.exit(0)
    else:
        print(f"\\n韧性测试失败: {results.get('error', 'Unknown error')}")
        sys.exit(1)


if __name__ == "__main__":
    main()