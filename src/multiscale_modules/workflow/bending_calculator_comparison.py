#!/usr/bin/env python3
"""
弯曲刚度计算方法对比模块
比较不同计算方法的结果和特点
"""

import os
import numpy as np
from pathlib import Path
from typing import Dict, List
import matplotlib.pyplot as plt

# 导入不同的计算器
from bending_rigidity_calculator import MultiscaleBendingRigidityCalculator as BendingRigidityCalculator  # 带修正版本
from bending_rigidity_calculator_no_correction import PureBendingRigidityCalculator  # 纯理论版本
from dft_based_bending_calculator import DFTBasedBendingCalculator  # DFT版本


class BendingMethodComparison:
    """
    比较不同弯曲刚度计算方法
    """
    
    def __init__(self, output_dir: str = "./comparison_results"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        # 初始化不同的计算器
        self.calculators = {
            'corrected': BendingRigidityCalculator(output_dir),
            'pure_theory': PureBendingRigidityCalculator(output_dir),
            'dft_based': DFTBasedBendingCalculator(output_dir)
        }
        
        # 文献参考值
        self.literature_values = {
            'Yang_2012': 1.44,  # eV
            'Kudin_2001': 1.49,  # eV
            'Lu_1997': 1.40,    # eV
            'Experimental': 1.2  # eV (估计值)
        }
    
    def compare_methods(self, structure_file_path: str) -> Dict:
        """
        对同一结构使用不同方法计算弯曲刚度
        """
        print(f"\n{'='*80}")
        print(f"弯曲刚度计算方法对比")
        print(f"结构文件: {structure_file_path}")
        print(f"{'='*80}")
        
        results = {}
        
        # 1. 带修正的Yang理论
        print("\n1. 带修正的Yang理论方法:")
        print("-" * 40)
        try:
            corrected_results = self.calculators['corrected'].calculate_from_structure_file(structure_file_path)
            results['corrected'] = {
                'D_2D': corrected_results['D_2D_corrected'],
                'correction_factor': corrected_results['correction_factor'],
                'method': 'Yang理论 + 结构修正',
                'details': corrected_results
            }
            print(f"弯曲刚度: {corrected_results['D_2D_corrected']:.4f} eV")
            print(f"修正因子: {corrected_results['correction_factor']:.3f}")
        except Exception as e:
            print(f"计算失败: {e}")
            results['corrected'] = {'error': str(e)}
        
        # 2. 纯理论方法
        print("\n2. 纯Yang理论方法 (无修正):")
        print("-" * 40)
        try:
            pure_results = self.calculators['pure_theory'].calculate_from_structure_file(structure_file_path)
            results['pure_theory'] = {
                'D_2D': pure_results['D_2D_pure'],
                'correction_factor': 1.0,
                'method': '纯Yang理论',
                'details': pure_results
            }
            print(f"弯曲刚度: {pure_results['D_2D_pure']:.4f} eV")
            print(f"与文献值偏差: {abs(pure_results['D_2D_pure'] - 1.44)/1.44*100:.1f}%")
        except Exception as e:
            print(f"计算失败: {e}")
            results['pure_theory'] = {'error': str(e)}
        
        # 3. DFT方法
        print("\n3. DFT方法 (Yang 2012论文方法):")
        print("-" * 40)
        try:
            dft_results = self.calculators['dft_based'].calculate_from_structure_file(structure_file_path)
            results['dft_based'] = {
                'D_2D': dft_results['D_2D_dft'],
                'method': 'DFT (VASP/QE)',
                'details': dft_results
            }
            print(f"弯曲刚度: {dft_results['D_2D_dft']:.4f} eV")
            print(f"计算方法: {dft_results.get('method', 'DFT')}")
        except Exception as e:
            print(f"计算失败: {e}")
            results['dft_based'] = {'error': str(e)}
        
        # 4. 总结对比
        self._print_comparison_summary(results)
        
        # 5. 生成对比图
        self._plot_comparison(results)
        
        return results
    
    def _print_comparison_summary(self, results: Dict) -> None:
        """
        打印对比总结
        """
        print(f"\n{'='*80}")
        print("计算结果对比总结")
        print(f"{'='*80}")
        print(f"{'方法':<20} {'弯曲刚度 (eV)':<15} {'与文献值偏差':<15} {'备注':<30}")
        print("-" * 80)
        
        # 文献值
        lit_value = self.literature_values['Yang_2012']
        
        # 各方法结果
        for method_name, method_results in results.items():
            if 'error' in method_results:
                print(f"{method_name:<20} {'失败':<15} {'-':<15} {method_results['error'][:30]:<30}")
                continue
            
            D_2D = method_results['D_2D']
            deviation = abs(D_2D - lit_value) / lit_value * 100
            note = method_results['method']
            
            print(f"{method_name:<20} {D_2D:<15.4f} {deviation:<15.1f}% {note:<30}")
        
        # 文献值
        print("-" * 80)
        print(f"{'文献值 (Yang 2012)':<20} {lit_value:<15.4f} {0.0:<15.1f}% {'参考标准':<30}")
        print(f"{'='*80}\n")
    
    def _plot_comparison(self, results: Dict) -> None:
        """
        生成对比图
        """
        plt.figure(figsize=(10, 6))
        
        # 准备数据
        methods = []
        values = []
        colors = []
        
        # 添加计算结果
        method_colors = {
            'corrected': 'blue',
            'pure_theory': 'green',
            'dft_based': 'red'
        }
        
        for method_name, method_results in results.items():
            if 'error' not in method_results:
                methods.append(method_results['method'])
                values.append(method_results['D_2D'])
                colors.append(method_colors.get(method_name, 'gray'))
        
        # 添加文献值
        methods.append('文献值 (Yang 2012)')
        values.append(self.literature_values['Yang_2012'])
        colors.append('black')
        
        # 绘制条形图
        bars = plt.bar(range(len(methods)), values, color=colors, alpha=0.7)
        
        # 添加数值标签
        for i, (method, value) in enumerate(zip(methods, values)):
            plt.text(i, value + 0.02, f'{value:.3f}', ha='center', va='bottom')
        
        # 添加参考线
        plt.axhline(y=self.literature_values['Yang_2012'], color='black', 
                   linestyle='--', alpha=0.5, label='文献参考值')
        
        # 设置图形属性
        plt.xlabel('计算方法')
        plt.ylabel('弯曲刚度 (eV)')
        plt.title('石墨烯弯曲刚度计算方法对比')
        plt.xticks(range(len(methods)), methods, rotation=45, ha='right')
        plt.grid(True, alpha=0.3)
        plt.legend()
        plt.tight_layout()
        
        # 保存图形
        plot_file = self.output_dir / 'bending_methods_comparison.png'
        plt.savefig(plot_file, dpi=300)
        plt.close()
        
        print(f"对比图已保存: {plot_file}")
    
    def analyze_method_characteristics(self) -> None:
        """
        分析不同方法的特点
        """
        print(f"\n{'='*80}")
        print("弯曲刚度计算方法特点分析")
        print(f"{'='*80}")
        
        characteristics = {
            '带修正的Yang理论': {
                '优点': [
                    '计算速度快',
                    '能匹配文献值',
                    '考虑了结构缺陷的影响'
                ],
                '缺点': [
                    '依赖经验修正因子',
                    '物理意义不够明确',
                    '可能导致非物理结果（缺陷结构超过完美结构）'
                ],
                '适用场景': '快速筛选和初步优化'
            },
            '纯Yang理论': {
                '优点': [
                    '物理意义明确',
                    '保证缺陷结构不超过完美结构',
                    '无需经验参数'
                ],
                '缺点': [
                    '绝对值与文献有较大偏差',
                    '可能低估弯曲刚度',
                    '简化了电子结构'
                ],
                '适用场景': '理论研究和相对比较'
            },
            'DFT方法': {
                '优点': [
                    '第一性原理，无需经验参数',
                    '考虑了完整的电子结构',
                    '结果最可靠'
                ],
                '缺点': [
                    '计算成本极高',
                    '需要大量计算资源',
                    '对大系统不实用'
                ],
                '适用场景': '精确计算和方法验证'
            }
        }
        
        for method, chars in characteristics.items():
            print(f"\n{method}:")
            print("-" * 40)
            
            print("优点:")
            for advantage in chars['优点']:
                print(f"  • {advantage}")
            
            print("\n缺点:")
            for disadvantage in chars['缺点']:
                print(f"  • {disadvantage}")
            
            print(f"\n适用场景: {chars['适用场景']}")
        
        print(f"\n{'='*80}")
        
        # 推荐策略
        print("\n推荐的使用策略:")
        print("-" * 40)
        print("1. 多目标优化阶段：使用纯Yang理论方法")
        print("   - 确保物理合理性")
        print("   - 计算效率高")
        print("   - 相对值可靠")
        print("\n2. 最终验证阶段：使用DFT方法")
        print("   - 对优化得到的最佳结构进行精确计算")
        print("   - 验证理论方法的准确性")
        print("\n3. 快速估算：使用带修正的方法")
        print("   - 需要与文献值对比时")
        print("   - 初步筛选候选结构时")


def main():
    """
    主函数：演示不同方法的对比
    """
    # 测试文件
    test_file = "/home/rc/BO/20250612-2/src/testing/bending/orginal_reconstructed_from_xpfc.data"
    
    if not os.path.exists(test_file):
        print(f"测试文件不存在: {test_file}")
        return
    
    # 创建比较器
    comparator = BendingMethodComparison()
    
    # 进行方法对比
    results = comparator.compare_methods(test_file)
    
    # 分析方法特点
    comparator.analyze_method_characteristics()
    
    # 生成建议
    print("\n" + "="*80)
    print("针对多目标优化的建议:")
    print("="*80)
    print("基于以上分析，建议在多目标优化中使用纯Yang理论方法，原因如下：")
    print("1. 保证物理合理性：缺陷结构的弯曲刚度不会超过完美石墨烯")
    print("2. 计算效率：可以快速评估大量候选结构")
    print("3. 相对可靠：虽然绝对值有偏差，但相对大小关系合理")
    print("4. 后续验证：可以对优化得到的Pareto前沿结构使用DFT进行精确计算")
    print("="*80)


if __name__ == "__main__":
    main()