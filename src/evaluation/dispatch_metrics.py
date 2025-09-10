"""Dispatch evaluation module

Calculate dispatch performance metrics and constraint activity statistics
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Tuple
from datetime import datetime

from ..core.config import get_config
from ..core.logger import get_logger
from ..core.utils import save_json


class DispatchEvaluator:
    """Dispatch evaluator"""
    
    def __init__(self, config=None):
        self.config = config or get_config()
        self.logger = get_logger(self.__class__.__name__)
    
    def evaluate_dispatch(self, solution: Dict) -> Dict:
        """Evaluate dispatch results
        
        Args:
            solution: Optimized dispatch results
            
        Returns:
            Evaluation metrics dictionary
        """
        metrics = {
            'total_cost': solution['optimal_value'],
            'cost_breakdown': self._calculate_cost_breakdown(solution),
            'constraint_analysis': self._analyze_constraints(solution),
            'system_performance': self._calculate_system_performance(solution),
            'storage_analysis': self._analyze_storage_operation(solution)
        }
        
        self.logger.info(f"Dispatch evaluation completed, total cost: {metrics['total_cost']:.2f}")
        return metrics
    
    def _calculate_cost_breakdown(self, solution: Dict) -> Dict:
        """Calculate cost breakdown"""
        T = len(solution['time_periods'])
        
        # Generation cost
        generation_cost = 0
        for gen_name, gen_data in solution['generation'].items():
            generation_cost += np.sum(gen_data['cost'])
        
        # Storage cost
        storage_cost = 0
        for storage_name, storage_data in solution['storage'].items():
            charge_cost = np.sum(storage_data['charge_power']) * 10
            discharge_cost = np.sum(storage_data['discharge_power']) * 10
            storage_cost += charge_cost + discharge_cost
        
        # Deviation cost
        load_shedding_cost = np.sum(solution['system']['load_shedding']) * 1000
        curtailment_cost = np.sum(solution['system']['renewable_curtailment']) * 50
        
        total_cost = generation_cost + storage_cost + load_shedding_cost + curtailment_cost
        
        return {
            'generation_cost': generation_cost,
            'storage_cost': storage_cost,
            'load_shedding_cost': load_shedding_cost,
            'curtailment_cost': curtailment_cost,
            'total_cost': total_cost,
            'cost_percentage': {
                'generation': generation_cost / total_cost * 100,
                'storage': storage_cost / total_cost * 100,
                'load_shedding': load_shedding_cost / total_cost * 100,
                'curtailment': curtailment_cost / total_cost * 100
            }
        }
    
    def _analyze_constraints(self, solution: Dict) -> Dict:
        """Analyze constraint activity"""
        T = len(solution['time_periods'])
        
        # Analyze power balance constraints
        power_balance_violations = []
        for t in range(T):
            total_gen = sum(gen_data['power'][t] for gen_data in solution['generation'].values())
            total_storage_discharge = sum(storage_data['discharge_power'][t] for storage_data in solution['storage'].values())
            total_storage_charge = sum(storage_data['charge_power'][t] for storage_data in solution['storage'].values())
            
            renewable = solution['system']['renewable_forecast'][t]
            curtailment = solution['system']['renewable_curtailment'][t]
            load = solution['system']['load_forecast'][t]
            shedding = solution['system']['load_shedding'][t]
            
            balance = total_gen + renewable - curtailment + total_storage_discharge - total_storage_charge - load + shedding
            power_balance_violations.append(abs(balance))
        
        # Analyze storage constraints
        storage_constraint_violations = {}
        for storage_name, storage_data in solution['storage'].items():
            soc_violations = []
            for t in range(T):
                soc = storage_data['soc'][t]
                if soc < 0.1 or soc > 0.9:
                    soc_violations.append(abs(soc - 0.5))
                else:
                    soc_violations.append(0)
            storage_constraint_violations[storage_name] = soc_violations
        
        return {
            'power_balance_violations': power_balance_violations,
            'storage_constraint_violations': storage_constraint_violations,
            'max_power_balance_violation': max(power_balance_violations),
            'avg_power_balance_violation': np.mean(power_balance_violations)
        }
    
    def _calculate_system_performance(self, solution: Dict) -> Dict:
        """Calculate system performance metrics"""
        T = len(solution['time_periods'])
        
        # Load satisfaction rate
        total_load = np.sum(solution['system']['load_forecast'])
        total_shedding = np.sum(solution['system']['load_shedding'])
        load_satisfaction_rate = (total_load - total_shedding) / total_load * 100
        
        # Renewable energy utilization rate
        total_renewable = np.sum(solution['system']['renewable_forecast'])
        total_curtailment = np.sum(solution['system']['renewable_curtailment'])
        renewable_utilization_rate = (total_renewable - total_curtailment) / total_renewable * 100
        
        # System efficiency
        total_generation = 0
        for gen_data in solution['generation'].values():
            total_generation += np.sum(gen_data['power'])
        
        system_efficiency = (total_load - total_shedding) / total_generation * 100
        
        return {
            'load_satisfaction_rate': load_satisfaction_rate,
            'renewable_utilization_rate': renewable_utilization_rate,
            'system_efficiency': system_efficiency,
            'total_load': total_load,
            'total_shedding': total_shedding,
            'total_renewable': total_renewable,
            'total_curtailment': total_curtailment
        }
    
    def _analyze_storage_operation(self, solution: Dict) -> Dict:
        """Analyze energy storage operation"""
        storage_analysis = {}
        
        for storage_name, storage_data in solution['storage'].items():
            soc = storage_data['soc']
            charge_power = storage_data['charge_power']
            discharge_power = storage_data['discharge_power']
            
            # SoC statistics
            soc_stats = {
                'min_soc': np.min(soc),
                'max_soc': np.max(soc),
                'avg_soc': np.mean(soc),
                'soc_variance': np.var(soc)
            }
            
            # Charge/discharge statistics
            charge_stats = {
                'total_charge': np.sum(charge_power),
                'max_charge': np.max(charge_power),
                'avg_charge': np.mean(charge_power),
                'charge_hours': np.sum(charge_power > 0)
            }
            
            discharge_stats = {
                'total_discharge': np.sum(discharge_power),
                'max_discharge': np.max(discharge_power),
                'avg_discharge': np.mean(discharge_power),
                'discharge_hours': np.sum(discharge_power > 0)
            }
            
            storage_analysis[storage_name] = {
                'soc_stats': soc_stats,
                'charge_stats': charge_stats,
                'discharge_stats': discharge_stats
            }
        
        return storage_analysis
    
    def save_evaluation_results(self, metrics: Dict, output_path: str) -> None:
        """Save evaluation results"""
        # Save complete evaluation results
        save_json(metrics, output_path)
        
        # Save cost breakdown CSV
        cost_csv_path = output_path.replace('.json', '_costs.csv')
        cost_df = pd.DataFrame([metrics['cost_breakdown']])
        cost_df.to_csv(cost_csv_path, index=False)
        
        # Save system performance CSV
        perf_csv_path = output_path.replace('.json', '_performance.csv')
        perf_df = pd.DataFrame([metrics['system_performance']])
        perf_df.to_csv(perf_csv_path, index=False)
        
        self.logger.info(f"Evaluation results saved: {output_path}")


def calculate_dispatch_metrics(solution: Dict) -> Dict:
    """Calculate dispatch metrics (convenience function)"""
    evaluator = DispatchEvaluator()
    return evaluator.evaluate_dispatch(solution)
