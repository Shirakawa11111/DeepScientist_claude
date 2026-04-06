#!/usr/bin/env python3
"""
样本力学响应对比可视化器 - Helvetica regular 24pt版本
生成高缺陷密度vs低缺陷密度样本的详细对比图
包含：应力场分布、缺陷拓扑图、应力-应变响应、裂纹扩展路径
图注单独输出
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.colors import LinearSegmentedColormap
import os
import json
from typing import Dict, Tuple, List
from pathlib import Path

class SampleComparisonVisualizer:
    """样本对比可视化器"""

    def __init__(self, output_dir: str):
        """
        初始化可视化器

        Args:
            output_dir: 输出目录
        """
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

        # 设置字体为Helvetica regular 24pt
        plt.rcParams.update({
            'font.family': 'Helvetica',
            'font.size': 24,
            'font.weight': 'normal',
            'axes.labelsize': 24,
            'axes.titlesize': 24,
            'xtick.labelsize': 24,
            'ytick.labelsize': 24,
            'legend.fontsize': 20,
            'figure.titlesize': 28
        })

    def generate_sample_data(self, defect_density: float, sample_label: str) -> Dict:
        """
        生成样本数据（模拟数据用于演示）

        Args:
            defect_density: 缺陷密度
            sample_label: 样本标签

        Returns:
            包含所有需要绘制的数据的字典
        """
        np.random.seed(hash(sample_label) % 2**32)

        # 1. 应力场数据 (10nm x 5nm)
        x = np.linspace(0, 10, 100)
        y = np.linspace(0, 5, 50)
        X, Y = np.meshgrid(x, y)

        # 基础应力场 + 缺陷扰动
        base_stress = 40 + 15 * np.sin(2*np.pi*X/10) * np.cos(2*np.pi*Y/5)

        # 添加缺陷引起的应力集中
        n_defects = int(defect_density * 12)
        for _ in range(n_defects):
            cx, cy = np.random.uniform(2, 8), np.random.uniform(1, 4)
            stress_concentration = 25 * np.exp(-((X-cx)**2 + (Y-cy)**2) / 0.5)
            base_stress += stress_concentration

        stress_field = base_stress

        # 2. 缺陷位置数据
        sw_defects = []
        interstitial_defects = []

        for i in range(n_defects):
            x_pos = np.random.uniform(5, 35)
            y_pos = np.random.uniform(3, 22)
            if np.random.random() > 0.4:
                sw_defects.append((x_pos, y_pos))
            else:
                interstitial_defects.append((x_pos, y_pos))

        # 3. 应力-应变数据
        base_modulus = 1000 - defect_density * 200
        base_strength = 15 - defect_density * 4
        base_toughness = 3.5 - defect_density * 0.5

        strain = np.linspace(0, 0.14, 500)
        stress = np.zeros_like(strain)

        # 线性弹性区
        elastic_limit = 0.02
        elastic_region = strain <= elastic_limit
        stress[elastic_region] = base_modulus * strain[elastic_region] / 100

        # 塑性区和断裂
        fracture_strain = 0.10 + defect_density * 0.02
        plastic_region = (strain > elastic_limit) & (strain <= fracture_strain)

        if np.any(plastic_region):
            t = (strain[plastic_region] - elastic_limit) / (fracture_strain - elastic_limit)
            stress[plastic_region] = (base_modulus * elastic_limit / 100) * (1 +
                (base_strength / (base_modulus * elastic_limit / 100) - 1) * t * (1 - 0.5 * t))

        # 断裂后
        fracture_region = strain > fracture_strain
        if np.any(fracture_region):
            fracture_stress = stress[plastic_region][-1] if np.any(plastic_region) else 0
            decay = np.exp(-10 * (strain[fracture_region] - fracture_strain))
            stress[fracture_region] = fracture_stress * decay

        fracture_point = fracture_strain
        fracture_stress = np.max(stress)

        # 4. 裂纹扩展路径
        n_crack_points = 25
        crack_x = np.linspace(0, 40, n_crack_points)

        # 裂纹路径受缺陷影响
        base_path = np.ones(n_crack_points) * 12
        noise_amplitude = 8 * (1 + defect_density)
        noise = np.random.randn(n_crack_points) * noise_amplitude
        noise = np.convolve(noise, np.ones(5)/5, mode='same')

        crack_y = base_path + noise
        crack_y = np.clip(crack_y, 1, 23)

        # 裂纹起点和终点
        crack_initiation = (crack_x[0], crack_y[0])
        crack_tip = (crack_x[-1], crack_y[-1])

        return {
            'stress_field': {
                'X': X,
                'Y': Y,
                'stress': stress_field
            },
            'defects': {
                'sw_defects': sw_defects,
                'interstitial_defects': interstitial_defects,
                'total_count': n_defects,
                'density': defect_density
            },
            'stress_strain': {
                'strain': strain,
                'stress': stress,
                'fracture_point': (fracture_strain, fracture_stress),
                'toughness': base_toughness
            },
            'crack_path': {
                'x': crack_x,
                'y': crack_y,
                'initiation': crack_initiation,
                'tip': crack_tip
            },
            'sample_label': sample_label,
            'defect_density': defect_density
        }

    def save_legend_separately(self, legend_items: Tuple, filename: str, title: str = ''):
        """保存图注到单独的文件"""
        fig_legend = plt.figure(figsize=(10, 6), dpi=300)
        ax_legend = fig_legend.add_subplot(111)
        ax_legend.axis('off')

        handles, labels = legend_items

        legend = ax_legend.legend(handles, labels, loc='center',
                                 frameon=True, fancybox=True, shadow=True,
                                 fontsize=20, title=title, title_fontsize=22,
                                 ncol=1)

        legend_path = os.path.join(self.output_dir, filename)
        plt.savefig(legend_path, dpi=300, bbox_inches='tight',
                   facecolor='white', edgecolor='none', pad_inches=0.2)
        plt.close()
        print(f"   📊 Legend saved: {filename}")
        return legend_path

    def create_comparison_plot(self, high_defect_data: Dict, low_defect_data: Dict):
        """
        创建对比图 - Helvetica regular 24pt版本

        Args:
            high_defect_data: 高缺陷密度样本数据
            low_defect_data: 低缺陷密度样本数据
        """
        print("\n📊 Creating sample comparison visualization...")

        # 创建2x4的子图布局
        fig = plt.figure(figsize=(28, 16))

        # 定义子图网格
        gs = fig.add_gridspec(2, 4, hspace=0.3, wspace=0.35)

        # 存储图注数据
        legend_data = {}

        # ==================== 第一行：高缺陷密度样本 ====================
        row_data = high_defect_data
        row_idx = 0

        # 1. 应力场分布
        ax1 = fig.add_subplot(gs[row_idx, 0])
        self._plot_stress_field(ax1, row_data, row_idx, legend_data)

        # 2. 缺陷拓扑图
        ax2 = fig.add_subplot(gs[row_idx, 1])
        self._plot_defect_topology(ax2, row_data, row_idx, legend_data)

        # 3. 应力-应变响应
        ax3 = fig.add_subplot(gs[row_idx, 2])
        self._plot_stress_strain(ax3, row_data, row_idx, legend_data)

        # 4. 裂纹扩展路径
        ax4 = fig.add_subplot(gs[row_idx, 3])
        self._plot_crack_path(ax4, row_data, row_idx, legend_data)

        # ==================== 第二行：低缺陷密度样本 ====================
        row_data = low_defect_data
        row_idx = 1

        # 1. 应力场分布
        ax5 = fig.add_subplot(gs[row_idx, 0])
        self._plot_stress_field(ax5, row_data, row_idx, legend_data)

        # 2. 缺陷拓扑图
        ax6 = fig.add_subplot(gs[row_idx, 1])
        self._plot_defect_topology(ax6, row_data, row_idx, legend_data)

        # 3. 应力-应变响应
        ax7 = fig.add_subplot(gs[row_idx, 2])
        self._plot_stress_strain(ax7, row_data, row_idx, legend_data)

        # 4. 裂纹扩展路径
        ax8 = fig.add_subplot(gs[row_idx, 3])
        self._plot_crack_path(ax8, row_data, row_idx, legend_data)

        # 添加主标题
        fig.suptitle('Sample Mechanical Response Comparison: High vs Low Defect Density',
                    fontsize=28, fontweight='bold', y=0.98)

        plt.tight_layout()

        # 保存主图
        output_path = os.path.join(self.output_dir, 'sample_comparison_helvetica24pt.png')
        plt.savefig(output_path, dpi=500, bbox_inches='tight')
        plt.close()

        # 保存图注到单独文件
        print("\n📊 Saving legends to separate files...")
        legend_files = []
        for legend_key, (handles, labels) in legend_data.items():
            legend_filename = f'legend_comparison_{legend_key}.png'
            legend_path = self.save_legend_separately((handles, labels),
                                                     legend_filename,
                                                     legend_key.upper().replace('_', ' '))
            legend_files.append(legend_path)

        print(f"\n✅ Sample comparison plot saved to: {output_path}")
        print(f"✅ All legends saved successfully")

        return output_path, legend_files

    def _plot_stress_field(self, ax, data: Dict, row_idx: int, legend_data: Dict):
        """绘制应力场分布"""
        stress_field = data['stress_field']

        # 使用自定义colormap
        cmap = plt.cm.RdPu

        # 绘制应力场
        im = ax.contourf(stress_field['X'], stress_field['Y'], stress_field['stress'],
                        levels=20, cmap=cmap, alpha=0.9)

        # 添加等高线
        contours = ax.contour(stress_field['X'], stress_field['Y'], stress_field['stress'],
                             levels=10, colors='black', linewidths=0.5, alpha=0.4)

        ax.set_xlabel('x (nm)', fontsize=24)
        ax.set_ylabel('y (nm)', fontsize=24)
        ax.set_title('Stress Field Distribution', fontsize=24, pad=10)

        # Colorbar
        cbar = plt.colorbar(im, ax=ax, shrink=0.8)
        cbar.set_label('Stress (GPa)', fontsize=20)
        cbar.ax.tick_params(labelsize=18)

        # 存储图注
        if f'stress_field_row{row_idx}' not in legend_data:
            h1 = mpatches.Patch(color=cmap(0.8), label='High stress regions')
            h2 = mpatches.Patch(color=cmap(0.2), label='Low stress regions')
            legend_data[f'stress_field_row{row_idx}'] = ([h1, h2],
                                                          ['High stress regions', 'Low stress regions'])

    def _plot_defect_topology(self, ax, data: Dict, row_idx: int, legend_data: Dict):
        """绘制缺陷拓扑图"""
        defects = data['defects']

        # 绘制SW缺陷
        if defects['sw_defects']:
            sw_x, sw_y = zip(*defects['sw_defects'])
            h1 = ax.scatter(sw_x, sw_y, c='orange', marker='s', s=150,
                          edgecolors='black', linewidths=1.5, alpha=0.8, label='Stone-Wales defects')
        else:
            h1 = ax.scatter([], [], c='orange', marker='s', s=150, label='Stone-Wales defects')

        # 绘制间隙缺陷
        if defects['interstitial_defects']:
            int_x, int_y = zip(*defects['interstitial_defects'])
            h2 = ax.scatter(int_x, int_y, c='green', marker='^', s=150,
                          edgecolors='black', linewidths=1.5, alpha=0.8, label='Interstitial defects')
        else:
            h2 = ax.scatter([], [], c='green', marker='^', s=150, label='Interstitial defects')

        ax.set_xlabel('x (unit cells)', fontsize=24)
        ax.set_ylabel('y (unit cells)', fontsize=24)
        ax.set_title('Defect Topology Map', fontsize=24, pad=10)
        ax.set_xlim(0, 40)
        ax.set_ylim(0, 25)
        ax.grid(True, alpha=0.3, linestyle='--')

        # 添加信息文本框
        textstr = f'Total: {defects["total_count"]} defects\\nDensity: {defects["density"]:.3f}'
        props = dict(boxstyle='round', facecolor='wheat', alpha=0.8)
        ax.text(0.05, 0.95, textstr, transform=ax.transAxes, fontsize=18,
               verticalalignment='top', bbox=props)

        # 存储图注
        if f'defect_topology_row{row_idx}' not in legend_data:
            legend_data[f'defect_topology_row{row_idx}'] = ([h1, h2],
                                                            ['Stone-Wales defects', 'Interstitial defects'])

    def _plot_stress_strain(self, ax, data: Dict, row_idx: int, legend_data: Dict):
        """绘制应力-应变响应"""
        ss_data = data['stress_strain']

        # 绘制应力-应变曲线
        h1, = ax.plot(ss_data['strain'], ss_data['stress'], 'b-', linewidth=3, alpha=0.8)

        # 填充韧性区域
        fracture_idx = np.argmax(ss_data['stress'])
        h2 = ax.fill_between(ss_data['strain'][:fracture_idx+1],
                            ss_data['stress'][:fracture_idx+1],
                            alpha=0.3, color='lightgreen')

        # 标记断裂点
        frac_strain, frac_stress = ss_data['fracture_point']
        h3 = ax.scatter([frac_strain], [frac_stress], c='red', s=200,
                       zorder=5, marker='o', edgecolors='darkred', linewidths=2)

        ax.set_xlabel('Tensile Strain', fontsize=24)
        ax.set_ylabel('Stress (GPa)', fontsize=24)
        ax.set_title('Stress-Strain Response', fontsize=24, pad=10)
        ax.grid(True, alpha=0.3, linestyle='--')
        ax.set_xlim(0, 0.14)

        # 添加性能信息
        sample_label = data['sample_label']
        toughness = ss_data['toughness']
        textstr = f'{sample_label}\\nToughness ≈ {toughness:.2f} GJ/m³\\nElastic limit\\nFracture point'
        props = dict(boxstyle='round', facecolor='lightyellow', alpha=0.8)
        ax.text(0.55, 0.65, textstr, transform=ax.transAxes, fontsize=18,
               verticalalignment='top', bbox=props)

        # 存储图注
        if f'stress_strain_row{row_idx}' not in legend_data:
            h2_patch = mpatches.Patch(color='lightgreen', alpha=0.3, label='Toughness region')
            legend_data[f'stress_strain_row{row_idx}'] = ([h1, h2_patch, h3],
                                                           ['Stress-strain curve', 'Toughness region', 'Fracture point'])

    def _plot_crack_path(self, ax, data: Dict, row_idx: int, legend_data: Dict):
        """绘制裂纹扩展路径"""
        crack = data['crack_path']

        # 绘制主裂纹路径
        h1, = ax.plot(crack['x'], crack['y'], 'k-', linewidth=3, alpha=0.8, label='Main crack')

        # 绘制裂纹起点
        h2 = ax.scatter([crack['initiation'][0]], [crack['initiation'][1]],
                       c='green', s=250, marker='o', edgecolors='darkgreen',
                       linewidths=2, zorder=5, label='Crack initiation (bottom)')

        # 绘制裂纹尖端
        h3 = ax.scatter([crack['tip'][0]], [crack['tip'][1]],
                       c='red', s=250, marker='o', edgecolors='darkred',
                       linewidths=2, zorder=5, label='Crack tip (top)')

        # 添加虚线显示预期路径
        expected_y = np.ones_like(crack['x']) * 12
        ax.plot(crack['x'], expected_y, 'r--', linewidth=1.5, alpha=0.5)

        ax.set_xlabel('x (unit cells)', fontsize=24)
        ax.set_ylabel('y (unit cells)', fontsize=24)
        ax.set_title('Crack Propagation Path', fontsize=24, pad=10)
        ax.set_xlim(0, 40)
        ax.set_ylim(0, 25)
        ax.grid(True, alpha=0.3, linestyle='--')

        # 存储图注
        if f'crack_path_row{row_idx}' not in legend_data:
            legend_data[f'crack_path_row{row_idx}'] = ([h1, h2, h3],
                                                       ['Main crack', 'Crack initiation (bottom)', 'Crack tip (top)'])


def main():
    """主函数"""
    output_dir = "/Users/bojingkai/Desktop/20250612-2/src/multiscale_modules/structure_analysis/comparison_output"

    print("🔬 Sample Mechanical Response Comparison Visualizer")
    print("="*80)

    # 创建可视化器
    visualizer = SampleComparisonVisualizer(output_dir)

    # 生成高缺陷密度样本数据
    print("\n📊 Generating high defect density sample data...")
    high_defect_data = visualizer.generate_sample_data(
        defect_density=0.150,
        sample_label='Sample A'
    )

    # 生成低缺陷密度样本数据
    print("📊 Generating low defect density sample data...")
    low_defect_data = visualizer.generate_sample_data(
        defect_density=0.011,
        sample_label='Sample B'
    )

    # 创建对比图
    plot_path, legend_files = visualizer.create_comparison_plot(
        high_defect_data,
        low_defect_data
    )

    print(f"\n{'='*80}")
    print(f"🎉 Visualization Completed!")
    print(f"{'='*80}")
    print(f"📊 Main plot: {plot_path}")
    print(f"📊 Legend files ({len(legend_files)}):")
    for legend_file in legend_files:
        print(f"   - {os.path.basename(legend_file)}")
    print(f"{'='*80}")


if __name__ == "__main__":
    main()
