#!/usr/bin/env python3
"""
石墨烯拉伸测试脚本
接受 graphene_minimized.data 文件，运行LAMMPS拉伸测试，计算杨氏模量和韧性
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

# 添加分析模块路径
sys.path.append(str(Path(__file__).parent))
from tensile_analysis import TensileAnalyzer


class TensileTest:
    """石墨烯拉伸测试执行器"""
    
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
        script_dir = Path(__file__).parent
        for required_file in self.required_files:
            source_file = script_dir / required_file
            if source_file.exists():
                shutil.copy2(source_file, workspace / required_file)
            else:
                print(f"警告: 缺少必需文件 {required_file}")
        
        return str(workspace)
    
    def create_lammps_input(self, workspace: str, structure_file: str) -> str:
        """创建LAMMPS输入脚本"""
        structure_path = Path(structure_file).name
        
        lammps_script = f"""# 石墨烯拉伸测试
# 自动生成的LAMMPS输入文件

# ----------- 1. 基本参数设置 -----------
log graphene_tensile.lammps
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

# ----------- 8. 拉伸测试 -----------
thermo_style    custom step v_strain v_stress_xx temp lx ly lz
thermo          500
thermo_modify   flush yes
log             graphene_tensile_stress_strain.log

fix             thermostat all nvt temp 5 5 0.01
fix             deform all deform 500 x erate 0.0002 remap x
dump            trajectory all custom 1000 graphene_tensile.lammpstrj id type x y z
dump_modify     trajectory sort id

run             500000

# ----------- 9. 保存结果 -----------
write_data      graphene_stretched.data
"""
        
        input_file = os.path.join(workspace, "tensile_test.in")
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
                timeout=3600  # 1小时超时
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
            
            print("LAMMPS计算成功完成")
            return True
            
        except subprocess.TimeoutExpired:
            print("LAMMPS计算超时")
            return False
        except Exception as e:
            print(f"LAMMPS运行异常: {e}")
            return False
    
    def analyze_results(self, workspace: str) -> Dict:
        """分析拉伸测试结果"""
        try:
            analyzer = TensileAnalyzer(workspace)
            results = analyzer.analyze()
            
            # 标准化结果格式
            standardized_results = {
                "youngs_modulus": results.get("youngs_modulus_gpa", 0.0),  # GPa
                "fracture_strength": results.get("fracture_strength_gpa", 0.0),  # GPa  
                "toughness": results.get("toughness_gj_per_m3", 0.0),  # GJ/m³
                "max_strain": results.get("max_strain", 0.0),
                "data_points": results.get("data_points", 0),
                "poisson_ratio": results.get("poisson_ratio", 0.16),  # 默认值
                "max_stress": results.get("fracture_strength_gpa", 0.0)  # 兼容性
            }
            
            return standardized_results
            
        except Exception as e:
            print(f"结果分析失败: {e}")
            return {
                "youngs_modulus": 0.0,
                "fracture_strength": 0.0, 
                "toughness": 0.0,
                "max_strain": 0.0,
                "data_points": 0,
                "error": str(e)
            }
    
    def run_test(self, structure_file: str, output_dir: str) -> Dict:
        """运行完整的拉伸测试"""
        print(f"开始拉伸测试: {structure_file}")
        
        try:
            # 1. 准备工作空间
            workspace = self.prepare_workspace(structure_file, output_dir)
            print(f"工作空间: {workspace}")
            
            # 2. 创建LAMMPS输入文件
            input_file = self.create_lammps_input(workspace, structure_file)
            print(f"LAMMPS输入文件: {input_file}")
            
            # 3. 运行LAMMPS
            print("运行LAMMPS计算...")
            if not self.run_lammps(input_file, workspace):
                return {"status": "failed", "error": "LAMMPS计算失败"}
            
            # 4. 分析结果
            print("分析结果...")
            results = self.analyze_results(workspace)
            results["status"] = "success"
            results["workspace"] = workspace
            
            # 5. 保存结果
            result_file = os.path.join(workspace, "tensile_results.json")
            with open(result_file, 'w') as f:
                json.dump(results, f, indent=2)
            
            print(f"拉伸测试完成!")
            print(f"  杨氏模量: {results['youngs_modulus']:.2f} GPa")
            print(f"  断裂强度: {results['fracture_strength']:.2f} GPa") 
            print(f"  韧性: {results['toughness']:.4f} GJ/m³")
            
            return results
            
        except Exception as e:
            print(f"拉伸测试失败: {e}")
            return {"status": "failed", "error": str(e)}


def main():
    parser = argparse.ArgumentParser(description="石墨烯拉伸测试")
    parser.add_argument("structure_file", help="输入结构文件 (graphene_minimized.data)")
    parser.add_argument("--output", "-o", default="./tensile_output", 
                       help="输出目录 (默认: ./tensile_output)")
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
    
    # 运行测试
    tester = TensileTest(args.lammps)
    results = tester.run_test(args.structure_file, args.output)
    
    if results.get("status") == "success":
        print("\\n拉伸测试成功完成!")
        sys.exit(0)
    else:
        print(f"\\n拉伸测试失败: {results.get('error', 'Unknown error')}")
        sys.exit(1)


if __name__ == "__main__":
    main()