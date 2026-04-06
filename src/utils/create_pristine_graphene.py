#!/usr/bin/env python3
"""
创建无缺陷的原始石墨烯结构作为对照组
"""

import os
import json
from multiscale_modules.workflow.graphene_pipeline import GrapheneWorkflow

def create_pristine_graphene():
    """创建无缺陷的石墨烯结构"""
    
    # 配置参数
    config = {
        "lattice_param": 1.421,
        "cell_numbers": [30, 30],
        "density_range": (0.0, 0.0),  # 零缺陷密度
        "defect_probabilities_input": {
            "Stone-Wales": 0.0,
            "5_7_single": 0.0,
            "interstitial": 0.0
        },
        "edge_types": {
            "top": "zigzag",
            "bottom": "zigzag", 
            "left": "armchair",
            "right": "armchair"
        },
        "output_dir": "./pristine_graphene_reference"
    }
    
    print("="*60)
    print("创建无缺陷石墨烯参考结构")
    print("="*60)
    
    # 创建输出目录
    os.makedirs(config["output_dir"], exist_ok=True)
    
    # 保存配置
    with open(f"{config['output_dir']}/config.json", 'w') as f:
        json.dump(config, f, indent=2)
    
    try:
        # 运行工作流
        print("\n开始执行工作流...")
        workflow = GrapheneWorkflow(config)
        workflow.execute()
        
        # 分析结果
        print("\n分析力学性能...")
        from tensile_analysis import TensileAnalyzer
        from bending_analysis import BendingAnalyzer
        
        # 拉伸分析
        tensile_analyzer = TensileAnalyzer(output_dir=config["output_dir"])
        tensile_results = tensile_analyzer.analyze()
        
        # 弯曲分析
        bending_analyzer = BendingAnalyzer(output_dir=config["output_dir"])
        bending_results = bending_analyzer.analyze()
        
        # 保存结果
        results = {
            "structure": "pristine_graphene",
            "defect_density": 0.0,
            "youngs_modulus_gpa": tensile_results["youngs_modulus_gpa"],
            "fracture_strength_gpa": tensile_results["fracture_strength_gpa"],
            "toughness_gj_per_m3": tensile_results["toughness_gj_per_m3"],
            "max_strain": tensile_results["max_strain"],
            "bending_rigidity_2D": bending_results["bending_rigidity_2D"],
            "max_bending_force": bending_results["max_force"]
        }
        
        with open(f"{config['output_dir']}/analysis_results.json", 'w') as f:
            json.dump(results, f, indent=2)
        
        print("\n" + "="*60)
        print("无缺陷石墨烯参考结果:")
        print("="*60)
        print(f"杨氏模量: {results['youngs_modulus_gpa']:.2f} GPa")
        print(f"断裂强度: {results['fracture_strength_gpa']:.2f} GPa")
        print(f"韧性: {results['toughness_gj_per_m3']:.4f} GJ/m³")
        print(f"最大应变: {results['max_strain']:.4f}")
        print(f"弯曲刚度: {results['bending_rigidity_2D']:.2f} eV")
        print(f"最大弯曲力: {results['max_bending_force']:.2f} eV/Å")
        
        return results
        
    except Exception as e:
        print(f"创建无缺陷石墨烯失败: {e}")
        raise

if __name__ == "__main__":
    create_pristine_graphene()