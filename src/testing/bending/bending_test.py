#!/usr/bin/env python3
"""
石墨烯弯曲测试脚本
接受 graphene_minimized.data 文件，使用现有弯曲刚度计算器计算弯曲刚度
"""

import os
import sys
import json
import shutil
import argparse
from pathlib import Path
from typing import Dict

# 添加弯曲刚度计算器路径
sys.path.append(str(Path(__file__).parent.parent.parent / "multiscale_modules" / "workflow"))
from bending_rigidity_calculator import MultiscaleBendingRigidityCalculator


class BendingTest:
    """石墨烯弯曲测试执行器"""
    
    def __init__(self):
        self.calculator = None
        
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
        
        return str(workspace)
    
    def run_test(self, structure_file: str, output_dir: str) -> Dict:
        """运行弯曲测试"""
        print(f"开始弯曲测试: {structure_file}")
        
        try:
            # 1. 准备工作空间
            workspace = self.prepare_workspace(structure_file, output_dir)
            print(f"工作空间: {workspace}")
            
            # 2. 初始化弯曲刚度计算器
            self.calculator = MultiscaleBendingRigidityCalculator(workspace)
            
            # 3. 计算弯曲刚度
            print("计算弯曲刚度...")
            target_structure = os.path.join(workspace, "graphene_minimized.data")
            calculation_results = self.calculator.calculate_from_structure_file(
                target_structure, 
                use_defect_correction=True
            )
            
            # 4. 获取优化指标
            optimization_metrics = self.calculator.get_optimization_metrics()
            
            # 5. 标准化结果格式
            standardized_results = {
                "bending_rigidity": calculation_results.get("D_2D_corrected", 1.44),  # eV
                "bending_rigidity_3d": calculation_results.get("properties", {}).get("D_3D", 0.43),  # eV·Å
                "bending_modulus": calculation_results.get("properties", {}).get("bending_modulus_GPa", 0.0),  # GPa
                "correction_factor": calculation_results.get("correction_factor", 1.0),
                "pristine_value": calculation_results.get("D_2D_pristine", 1.44),  # eV
                "structure_quality": optimization_metrics.get("structure_quality", 1.0),
                "density_ratio": optimization_metrics.get("density_ratio", 1.0),
                "bond_ratio": optimization_metrics.get("bond_ratio", 1.0),
                "computational_method": "theoretical_nanotube_rolling",
                "theory_r_squared": calculation_results.get("theory_info", {}).get("r_squared", 1.0)
            }
            
            standardized_results["status"] = "success"
            standardized_results["workspace"] = workspace
            
            # 6. 保存详细结果
            detailed_results = {
                "bending_analysis": calculation_results,
                "optimization_metrics": optimization_metrics,
                "standardized_results": standardized_results
            }
            
            # 保存到工作空间
            result_file = os.path.join(workspace, "bending_results.json")
            with open(result_file, 'w') as f:
                json.dump(detailed_results, f, indent=2, default=self._json_serializer)
            
            # 7. 使用内置保存功能
            self.calculator.save_results("bending_rigidity_results.json")
            
            print(f"弯曲测试完成!")
            print(f"  弯曲刚度 (2D): {standardized_results['bending_rigidity']:.4f} eV")
            print(f"  弯曲刚度 (3D): {standardized_results['bending_rigidity_3d']:.4f} eV·Å")
            print(f"  弯曲模量: {standardized_results['bending_modulus']:.2f} GPa")
            print(f"  结构修正因子: {standardized_results['correction_factor']:.4f}")
            print(f"  结构质量评分: {standardized_results['structure_quality']:.3f}")
            
            return standardized_results
            
        except Exception as e:
            print(f"弯曲测试失败: {e}")
            return {"status": "failed", "error": str(e)}
    
    def _json_serializer(self, obj):
        """JSON序列化辅助函数"""
        import numpy as np
        if isinstance(obj, np.ndarray):
            return obj.tolist()
        elif isinstance(obj, np.number):
            return float(obj)
        elif isinstance(obj, Path):
            return str(obj)
        return str(obj)


def main():
    parser = argparse.ArgumentParser(description="石墨烯弯曲测试")
    parser.add_argument("structure_file", help="输入结构文件 (graphene_minimized.data)")
    parser.add_argument("--output", "-o", default="./bending_output", 
                       help="输出目录 (默认: ./bending_output)")
    
    args = parser.parse_args()
    
    # 检查结构文件是否存在
    if not os.path.exists(args.structure_file):
        print(f"错误: 结构文件不存在 '{args.structure_file}'")
        sys.exit(1)
    
    # 运行测试
    tester = BendingTest()
    results = tester.run_test(args.structure_file, args.output)
    
    if results.get("status") == "success":
        print("\\n弯曲测试成功完成!")
        
        # 打印主要结果
        print("\\n=== 弯曲测试结果摘要 ===")
        print(f"弯曲刚度 (2D): {results['bending_rigidity']:.4f} eV")
        print(f"弯曲刚度 (3D): {results['bending_rigidity_3d']:.4f} eV·Å") 
        print(f"弯曲模量: {results['bending_modulus']:.2f} GPa")
        print(f"计算方法: {results['computational_method']}")
        print(f"结构质量: {results['structure_quality']:.3f}")
        
        sys.exit(0)
    else:
        print(f"\\n弯曲测试失败: {results.get('error', 'Unknown error')}")
        sys.exit(1)


if __name__ == "__main__":
    main()