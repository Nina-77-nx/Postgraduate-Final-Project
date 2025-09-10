"""Dispatch visualization module

Plot dispatch curves, cost analysis charts, etc.
"""

import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from typing import Dict, Optional
from datetime import datetime

from ..core.config import get_config
from ..core.logger import get_logger
from ..core.utils import ensure_path

plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

logger = get_logger(__name__)


class DispatchVisualizer:
    """Dispatch visualizer"""

    def __init__(self, config=None):
        self.config = config or get_config()
        self.logger = get_logger(self.__class__.__name__)
        plt.style.use('seaborn-v0_8')
        sns.set_palette("husl")

    def plot_dispatch_curves(self, solution: Dict, save_path: Optional[str] = None) -> None:
        fig, axes = plt.subplots(3, 1, figsize=(12, 10))
        fig.suptitle('Economic Dispatch Results', fontsize=16, fontweight='bold')

        T = len(solution['time_periods'])
        time_periods = solution['time_periods']

        # 1) Power balance
        ax1 = axes[0]
        for gen_name, gen_data in solution['generation'].items():
            ax1.plot(time_periods, gen_data['power'], label=f'{gen_name}', linewidth=2)
        renewable_net = solution['system']['renewable_forecast'] - solution['system']['renewable_curtailment']
        ax1.plot(time_periods, renewable_net, label='Renewable (Net)', linewidth=2, linestyle='--')
        ax1.plot(time_periods, solution['system']['load_forecast'], label='Load Demand', linewidth=3, color='red')
        ax1.set_ylabel('Power (MW)')
        ax1.set_title('Power Balance')
        ax1.legend()
        ax1.grid(True, alpha=0.3)

        # 2) Energy storage
        ax2 = axes[1]
        for storage_name, storage_data in solution['storage'].items():
            ax2.plot(time_periods, storage_data['soc'], label=f'{storage_name} SoC', linewidth=2)
            ax2.plot(time_periods, storage_data['charge_power'], label=f'{storage_name} Charge', linewidth=1, linestyle=':')
            ax2.plot(time_periods, storage_data['discharge_power'], label=f'{storage_name} Discharge', linewidth=1, linestyle='-.')
        ax2.set_ylabel('SoC / Power (MW)')
        ax2.set_title('Energy Storage System Status')
        ax2.legend()
        ax2.grid(True, alpha=0.3)

        # 3) Deviation cost
        ax3 = axes[2]
        ax3.plot(time_periods, solution['system']['load_shedding'] * 1000, label='Load Shedding Cost', linewidth=2, linestyle='--')
        ax3.plot(time_periods, solution['system']['renewable_curtailment'] * 50, label='Curtailment Cost', linewidth=2, linestyle='-.')
        ax3.set_xlabel('Time (hours)')
        ax3.set_ylabel('Cost ($)')
        ax3.set_title('Deviation Cost')
        ax3.legend()
        ax3.grid(True, alpha=0.3)

        plt.tight_layout()
        if save_path:
            save_path = ensure_path(save_path)
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            self.logger.info(f"Dispatch curve plot saved: {save_path}")
        plt.close(fig)

    def plot_cost_breakdown(self, metrics: Dict, save_path: Optional[str] = None) -> None:
        cost_breakdown = metrics['cost_breakdown']
        labels = ['Generation', 'Storage', 'Load Shedding', 'Curtailment']
        values = [
            cost_breakdown['generation_cost'],
            cost_breakdown['storage_cost'],
            cost_breakdown['load_shedding_cost'],
            cost_breakdown['curtailment_cost']
        ]

        fig, ax = plt.subplots(figsize=(8, 5))
        bars = ax.bar(labels, values, color=sns.color_palette("husl", len(labels)))
        ax.set_ylabel('Cost ($)')
        ax.set_title('Cost Breakdown')
        for bar, val in zip(bars, values):
            ax.text(bar.get_x() + bar.get_width()/2., val, f'{val:.0f}', ha='center', va='bottom')
        ax.grid(True, axis='y', alpha=0.3)

        plt.tight_layout()
        if save_path:
            save_path = ensure_path(save_path)
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            self.logger.info(f"Cost breakdown plot saved: {save_path}")
        plt.close(fig)

    def plot_system_performance(self, metrics: Dict, save_path: Optional[str] = None) -> None:
        perf = metrics['system_performance']
        items = [
            ('Load Satisfaction Rate (%)', perf['load_satisfaction_rate']),
            ('Renewable Utilization Rate (%)', perf['renewable_utilization_rate']),
            ('System Efficiency (%)', perf['system_efficiency'])
        ]
        labels, values = zip(*items)

        fig, ax = plt.subplots(figsize=(8, 5))
        bars = ax.bar(labels, values, color=sns.color_palette("husl", len(labels)))
        ax.set_ylim(0, 100)
        for bar, val in zip(bars, values):
            ax.text(bar.get_x() + bar.get_width()/2., val, f'{val:.1f}%', ha='center', va='bottom')
        ax.set_title('System Performance')
        ax.grid(True, axis='y', alpha=0.3)

        plt.tight_layout()
        if save_path:
            save_path = ensure_path(save_path)
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            self.logger.info(f"System performance plot saved: {save_path}")
        plt.close(fig)


def create_dispatch_visualization(solution: Dict, metrics: Dict, output_dir: str = "reports/figures") -> None:
    vis = DispatchVisualizer()
    output_dir = ensure_path(output_dir)
    ts = datetime.now().strftime('%Y%m%d_%H%M%S')
    vis.plot_dispatch_curves(solution, f"{output_dir}/dispatch_curves_{ts}.png")
    vis.plot_cost_breakdown(metrics, f"{output_dir}/cost_breakdown_{ts}.png")
    vis.plot_system_performance(metrics, f"{output_dir}/system_performance_{ts}.png")
    logger.info("Dispatch visualization completed")
