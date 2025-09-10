"""Optimization dispatch model"""

import cvxpy as cp
import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional
from datetime import datetime

from ..core.config import get_config
from ..core.logger import get_logger
from ..core.utils import ensure_path, save_json


class EconomicDispatchOptimizer:
    """Economic dispatch optimizer"""
    
    def __init__(self, config=None):
        self.config = config or get_config()
        self.logger = get_logger(self.__class__.__name__)
        
    def solve_dispatch(self, scenario: Dict, solver: str = 'ECOS') -> Dict:
        """Solve economic dispatch optimization problem"""
        try:
            self.logger.info("Starting optimization model construction...")
            
            T = scenario['time_horizon']
            generators = scenario['generators']
            storage = scenario['storage']
            load_forecast = scenario['load_forecast']
            renewable_forecast = scenario.get('renewable_forecast', np.zeros(T))
            cost_params = scenario['cost_parameters']
            
            # Create decision variables
            variables = self._create_variables(T, generators, storage)
            
            # Build objective function and constraints
            objective = self._build_objective(variables, scenario)
            constraints = self._build_constraints(variables, scenario)
            
            # Solve optimization problem
            problem = cp.Problem(cp.Minimize(objective), constraints)
            problem.solve(solver=solver, verbose=False)
            
            if problem.status == cp.OPTIMAL:
                self.logger.info("Optimization solved successfully")
                return self._extract_solution(variables, scenario, problem)
            else:
                self.logger.error(f"Optimization solve failed: {problem.status}")
                raise ValueError(f"Optimization problem infeasible: {problem.status}")
                
        except Exception as e:
            self.logger.error(f"Optimization solve exception: {e}")
            raise
    
    def _create_variables(self, T: int, generators: Dict, storage: Dict) -> Dict:
        """Create decision variables"""
        variables = {}
        
        # Generator power output variables
        for gen_name in generators.keys():
            variables[f'p_{gen_name}'] = cp.Variable((T,), name=f'p_{gen_name}')
        
        # Energy storage system variables
        for storage_name in storage.keys():
            variables[f'p_ch_{storage_name}'] = cp.Variable((T,), name=f'p_ch_{storage_name}')
            variables[f'p_dis_{storage_name}'] = cp.Variable((T,), name=f'p_dis_{storage_name}')
            variables[f'soc_{storage_name}'] = cp.Variable((T,), name=f'soc_{storage_name}')
        
        # Power deviation variables
        variables['load_shedding'] = cp.Variable((T,), name='load_shedding')
        variables['renewable_curtailment'] = cp.Variable((T,), name='renewable_curtailment')
        
        return variables
    
    def _build_objective(self, variables: Dict, scenario: Dict) -> cp.Expression:
        """Build objective function"""
        T = scenario['time_horizon']
        generators = scenario['generators']
        storage = scenario['storage']
        cost_params = scenario['cost_parameters']
        
        # Generation cost
        generation_cost = 0
        for gen_name, gen_data in generators.items():
            p_gen = variables[f'p_{gen_name}']
            cost_coef = gen_data['cost_coefficient']
            generation_cost += cp.sum(cost_coef * p_gen)
        
        # Storage operation cost
        storage_cost = 0
        for storage_name, storage_data in storage.items():
            p_ch = variables[f'p_ch_{storage_name}']
            p_dis = variables[f'p_dis_{storage_name}']
            cost_coef = storage_data['cost_coefficient']
            storage_cost += cp.sum(cost_coef * (p_ch + p_dis))
        
        # Power deviation penalty
        load_shedding = variables['load_shedding']
        renewable_curtailment = variables['renewable_curtailment']
        
        deviation_cost = (
            cost_params['load_shedding_cost'] * cp.sum(load_shedding) +
            cost_params['renewable_curtailment_cost'] * cp.sum(renewable_curtailment)
        )
        
        return generation_cost + storage_cost + deviation_cost
    
    def _build_constraints(self, variables: Dict, scenario: Dict) -> List[cp.Constraint]:
        """Build constraint conditions"""
        T = scenario['time_horizon']
        generators = scenario['generators']
        storage = scenario['storage']
        load_forecast = scenario['load_forecast']
        renewable_forecast = scenario.get('renewable_forecast', np.zeros(T))
        
        constraints = []
        
        # Power balance constraints
        total_generation = sum(variables[f'p_{gen_name}'] for gen_name in generators.keys())
        total_storage_discharge = sum(variables[f'p_dis_{storage_name}'] for storage_name in storage.keys())
        total_storage_charge = sum(variables[f'p_ch_{storage_name}'] for storage_name in storage.keys())
        
        power_balance = (
            total_generation + 
            renewable_forecast - 
            variables['renewable_curtailment'] +
            total_storage_discharge - 
            total_storage_charge ==
            load_forecast - variables['load_shedding']
        )
        constraints.append(power_balance)
        
        # Generator unit constraints
        for gen_name, gen_data in generators.items():
            p_gen = variables[f'p_{gen_name}']
            constraints.append(p_gen >= gen_data['capacity_min'])
            constraints.append(p_gen <= gen_data['capacity_max'])
        
        # Energy storage system constraints
        for storage_name, storage_data in storage.items():
            p_ch = variables[f'p_ch_{storage_name}']
            p_dis = variables[f'p_dis_{storage_name}']
            soc = variables[f'soc_{storage_name}']
            
            constraints.append(p_ch >= 0)
            constraints.append(p_dis >= 0)
            constraints.append(p_ch <= storage_data['power_max'])
            constraints.append(p_dis <= storage_data['power_max'])
            constraints.append(soc >= storage_data['soc_min'])
            constraints.append(soc <= storage_data['soc_max'])
        
        # Non-negative constraints
        constraints.append(variables['load_shedding'] >= 0)
        constraints.append(variables['renewable_curtailment'] >= 0)
        
        return constraints
    
    def _extract_solution(self, variables: Dict, scenario: Dict, problem) -> Dict:
        """Extract optimization results"""
        T = scenario['time_horizon']
        generators = scenario['generators']
        storage = scenario['storage']
        
        solution = {
            'status': problem.status,
            'optimal_value': problem.value,
            'time_periods': list(range(T)),
            'timestamps': scenario['timestamps'],
            'generation': {},
            'storage': {},
            'system': {
                'load_forecast': scenario['load_forecast'],
                'renewable_forecast': scenario.get('renewable_forecast', np.zeros(T)),
                'load_shedding': variables['load_shedding'].value,
                'renewable_curtailment': variables['renewable_curtailment'].value
            }
        }
        
        # Extract generator unit results
        for gen_name in generators.keys():
            solution['generation'][gen_name] = {
                'power': variables[f'p_{gen_name}'].value,
                'cost': generators[gen_name]['cost_coefficient'] * variables[f'p_{gen_name}'].value
            }
        
        # Extract energy storage system results
        for storage_name in storage.keys():
            solution['storage'][storage_name] = {
                'charge_power': variables[f'p_ch_{storage_name}'].value,
                'discharge_power': variables[f'p_dis_{storage_name}'].value,
                'soc': variables[f'soc_{storage_name}'].value
            }
        
        return solution

    def save_results(self, solution: Dict, output_json_path: str) -> None:
        """Save optimization results: JSON, dispatch curve CSV, cost statistics CSV"""
        # Save JSON
        save_json(solution, output_json_path)

        # Save dispatch curve
        schedule_csv = output_json_path.replace('.json', '_schedule.csv')
        self._save_schedule_csv(solution, schedule_csv)

        # Save cost statistics
        cost_csv = output_json_path.replace('.json', '_costs.csv')
        self._save_cost_csv(solution, cost_csv)

    def _save_schedule_csv(self, solution: Dict, csv_path: str) -> None:
        T = len(solution['time_periods'])
        rows = []
        for t in range(T):
            row = {
                'timestamp': solution['timestamps'][t],
                'period': t,
                'load_forecast': float(solution['system']['load_forecast'][t]),
                'renewable_forecast': float(solution['system']['renewable_forecast'][t]),
                'load_shedding': float(solution['system']['load_shedding'][t]),
                'renewable_curtailment': float(solution['system']['renewable_curtailment'][t])
            }
            for gen_name, gen_data in solution['generation'].items():
                row[f'{gen_name}_power'] = float(gen_data['power'][t])
            for st_name, st_data in solution['storage'].items():
                row[f'{st_name}_charge'] = float(st_data['charge_power'][t])
                row[f'{st_name}_discharge'] = float(st_data['discharge_power'][t])
                row[f'{st_name}_soc'] = float(st_data['soc'][t])
            rows.append(row)
        pd.DataFrame(rows).to_csv(csv_path, index=False)

    def _save_cost_csv(self, solution: Dict, csv_path: str) -> None:
        records = []
        # Generation cost
        for gen_name, gen_data in solution['generation'].items():
            total_cost = float(np.sum(gen_data['cost']))
            records.append({
                'component': f'generation_{gen_name}',
                'type': 'generation',
                'total_cost': total_cost
            })
        # Storage (simplified cost: charge/discharge power * 10)
        for st_name, st_data in solution['storage'].items():
            total_cost = float(10 * (np.sum(st_data['charge_power']) + np.sum(st_data['discharge_power'])))
            records.append({
                'component': f'storage_{st_name}',
                'type': 'storage',
                'total_cost': total_cost
            })
        # Deviation cost
        load_shedding_cost = float(1000 * np.sum(solution['system']['load_shedding']))
        curtailment_cost = float(50 * np.sum(solution['system']['renewable_curtailment']))
        records.append({'component': 'load_shedding', 'type': 'deviation', 'total_cost': load_shedding_cost})
        records.append({'component': 'renewable_curtailment', 'type': 'deviation', 'total_cost': curtailment_cost})
        pd.DataFrame(records).to_csv(csv_path, index=False)


def run_dispatch_optimization(
    forecast_file: str,
    horizon: int = 24,
    output_dir: str = "experiments/results"
) -> Dict:
    """Run dispatch optimization"""
    from ..data.dispatch_loader import DispatchDataLoader
    
    # Load data
    loader = DispatchDataLoader()
    forecast_df = loader.load_forecast_data(forecast_file)
    scenario = loader.create_dispatch_scenario(forecast_df, horizon)
    
    # Solve optimization
    optimizer = EconomicDispatchOptimizer()
    solution = optimizer.solve_dispatch(scenario)
    
    # Save results
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = f"{output_dir}/dispatch_result_{timestamp}.json"
    optimizer.save_results(solution, output_path)
    
    return solution
