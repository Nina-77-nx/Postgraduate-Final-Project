"""IEEE 33-node system data generator.

Generate realistic IEEE 33-node distribution system data including:
- Network topology and parameters
- Time series load data
- Power flow results
- Multiple scenarios (normal, high load, low load)
"""

import numpy as np
import pandas as pd
from pathlib import Path
from typing import Dict, List, Tuple
import random

from ..core.config import get_config
from ..core.logger import get_logger
from ..core.utils import ensure_path

logger = get_logger(__name__)


class IEEE33Generator:
    """IEEE 33-node distribution system data generator."""
    
    def __init__(self, seed: int = 42):
        """Initialize generator with random seed."""
        self.seed = seed
        np.random.seed(seed)
        random.seed(seed)
        
        # IEEE 33-node system topology
        self.branches = [
            (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8), (8, 9), (9, 10), (10, 11),
            (11, 12), (12, 13), (13, 14), (14, 15), (15, 16), (16, 17), (17, 18), (2, 19), (19, 20),
            (20, 21), (21, 22), (3, 23), (23, 24), (24, 25), (6, 26), (26, 27), (27, 28), (28, 29),
            (29, 30), (30, 31), (31, 32), (32, 33)
        ]
        
        # Base load data (MW) for each node
        self.base_loads = {
            1: 0.0, 2: 0.1, 3: 0.09, 4: 0.12, 5: 0.06, 6: 0.06, 7: 0.2, 8: 0.15, 9: 0.15, 10: 0.09,
            11: 0.42, 12: 0.42, 13: 0.06, 14: 0.06, 15: 0.12, 16: 0.12, 17: 0.09, 18: 0.09, 19: 0.09,
            20: 0.42, 21: 0.42, 22: 0.06, 23: 0.06, 24: 0.12, 25: 0.12, 26: 0.06, 27: 0.06, 28: 0.12,
            29: 0.2, 30: 0.15, 31: 0.21, 32: 0.06, 33: 0.06
        }
        
        # Line parameters (resistance, reactance in pu)
        self.line_params = {
            (1, 2): (0.0922, 0.0470), (2, 3): (0.4930, 0.2511), (3, 4): (0.3660, 0.1864),
            (4, 5): (0.3811, 0.1941), (5, 6): (0.8190, 0.7070), (6, 7): (0.1872, 0.6188),
            (7, 8): (0.7114, 0.2351), (8, 9): (1.0300, 0.7400), (9, 10): (1.0440, 0.7400),
            (10, 11): (0.1966, 0.0650), (11, 12): (0.3744, 0.1238), (12, 13): (1.4680, 1.1550),
            (13, 14): (0.5416, 0.7129), (14, 15): (0.5910, 0.5260), (15, 16): (0.7463, 0.5450),
            (16, 17): (1.2890, 1.7210), (17, 18): (0.7320, 0.5740), (2, 19): (0.1640, 0.1565),
            (19, 20): (1.5042, 1.3554), (20, 21): (0.4095, 0.4784), (21, 22): (0.7089, 0.9373),
            (3, 23): (0.4512, 0.3083), (23, 24): (0.8980, 0.7091), (24, 25): (0.8960, 0.7011),
            (6, 26): (0.2030, 0.1034), (26, 27): (0.2842, 0.1447), (27, 28): (1.0590, 0.9337),
            (28, 29): (0.8042, 0.7006), (29, 30): (0.5075, 0.2585), (30, 31): (0.9744, 0.9630),
            (31, 32): (0.3105, 0.3619), (32, 33): (0.3410, 0.5302)
        }
    
    def generate_network_data(self) -> pd.DataFrame:
        """Generate network topology data."""
        network_data = []
        
        for i, (from_bus, to_bus) in enumerate(self.branches, 1):
            r, x = self.line_params[(from_bus, to_bus)]
            # Convert to admittance format
            y = 1 / (r + 1j * x)
            network_data.append({
                'Branch': i,
                'From_Bus': from_bus,
                'To_Bus': to_bus,
                'Resistance': r,
                'Reactance': x,
                'Admittance': f"{y.real:.4f}-{abs(y.imag):.4f}i"
            })
        
        return pd.DataFrame(network_data)
    
    def generate_load_patterns(self, hours: int = 24) -> Dict[str, np.ndarray]:
        """Generate realistic load patterns for different scenarios."""
        # Base daily pattern (typical residential load)
        base_pattern = np.array([
            0.6, 0.5, 0.4, 0.4, 0.4, 0.5, 0.7, 0.9, 1.0, 0.95, 0.9, 0.85,
            0.8, 0.75, 0.7, 0.65, 0.7, 0.8, 0.9, 1.0, 1.1, 1.0, 0.9, 0.7
        ])
        
        # Weekly pattern (weekend vs weekday)
        weekly_pattern = np.array([1.0, 1.0, 1.0, 1.0, 1.0, 0.8, 0.7])  # Mon-Sun
        
        # Seasonal pattern (summer vs winter)
        seasonal_pattern = np.array([0.8, 0.9, 1.0, 1.1, 1.2, 1.3, 1.2, 1.1, 1.0, 0.9, 0.8, 0.8])
        
        patterns = {}
        
        # Normal scenario
        normal = base_pattern.copy()
        patterns['normal'] = normal
        
        # High load scenario (summer peak)
        high_load = base_pattern * 1.3
        patterns['high_load'] = high_load
        
        # Low load scenario (winter off-peak)
        low_load = base_pattern * 0.7
        patterns['low_load'] = low_load
        
        # Renewable integration scenario (with solar)
        solar_pattern = np.array([
            0.0, 0.0, 0.0, 0.0, 0.0, 0.1, 0.3, 0.6, 0.8, 0.9, 1.0, 1.0,
            1.0, 0.9, 0.8, 0.6, 0.3, 0.1, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0
        ])
        renewable = base_pattern - 0.3 * solar_pattern
        patterns['renewable'] = renewable
        
        return patterns
    
    def generate_time_series_data(self, days: int = 7, scenario: str = 'normal') -> pd.DataFrame:
        """Generate time series load data for all nodes."""
        patterns = self.generate_load_patterns()
        pattern = patterns[scenario]
        
        # Generate data for multiple days
        total_hours = days * 24
        time_series = []
        
        for hour in range(total_hours):
            day_of_week = (hour // 24) % 7
            hour_of_day = hour % 24
            
            # Apply patterns
            load_factor = pattern[hour_of_day]
            
            # Add some randomness
            noise = np.random.normal(1.0, 0.05)
            load_factor *= noise
            
            # Generate loads for each node
            row = {'Hour': hour, 'Day': day_of_week + 1}
            for node in range(1, 34):
                base_load = self.base_loads[node]
                load = base_load * load_factor
                row[f'Node_{node}'] = max(0, load)  # Ensure non-negative
            
            time_series.append(row)
        
        return pd.DataFrame(time_series)
    
    def generate_power_flow_data(self, scenario: str = 'normal') -> pd.DataFrame:
        """Generate power flow results (simplified DC power flow)."""
        # Generate load data
        load_data = self.generate_time_series_data(days=1, scenario=scenario)
        
        # Simplified power flow calculation
        power_flow_results = []
        
        for _, row in load_data.iterrows():
            hour = row['Hour']
            
            # Calculate total system load
            total_load = sum(row[f'Node_{i}'] for i in range(1, 34))
            
            # Calculate losses (simplified)
            losses = total_load * 0.05  # Assume 5% losses
            
            # Calculate voltage drops (simplified)
            voltage_drops = {}
            for i in range(1, 34):
                # Simplified voltage calculation
                voltage_drops[f'V_{i}'] = 1.0 - (row[f'Node_{i}'] / 100) * 0.1
            
            # Calculate currents (simplified)
            currents = {}
            for from_bus, to_bus in self.branches:
                branch_load = row[f'Node_{to_bus}']
                currents[f'I_{from_bus}_{to_bus}'] = branch_load / 12.47  # Assume 12.47kV base
            
            result_row = {
                'Hour': hour,
                'Total_Load': total_load,
                'Total_Losses': losses,
                'System_Efficiency': (total_load - losses) / total_load
            }
            result_row.update(voltage_drops)
            result_row.update(currents)
            
            power_flow_results.append(result_row)
        
        return pd.DataFrame(power_flow_results)
    
    def save_all_data(self, output_dir: Path) -> Dict[str, str]:
        """Generate and save all IEEE 33-node data."""
        output_dir = ensure_path(output_dir)
        
        # Generate network data
        network_df = self.generate_network_data()
        network_file = output_dir / "IEEE33_Network.csv"
        network_df.to_csv(network_file, index=False)
        
        # Generate time series data for different scenarios
        scenarios = ['normal', 'high_load', 'low_load', 'renewable']
        time_series_files = {}
        
        for scenario in scenarios:
            ts_data = self.generate_time_series_data(days=7, scenario=scenario)
            ts_file = output_dir / f"IEEE33_Load_{scenario}.csv"
            ts_data.to_csv(ts_file, index=False)
            time_series_files[scenario] = str(ts_file)
        
        # Generate power flow data
        pf_data = self.generate_power_flow_data(scenario='normal')
        pf_file = output_dir / "IEEE33_PowerFlow.csv"
        pf_data.to_csv(pf_file, index=False)
        
        # Create Excel file with multiple sheets
        excel_file = output_dir / "IEEE33_Complete.xlsx"
        with pd.ExcelWriter(excel_file, engine='openpyxl') as writer:
            network_df.to_excel(writer, sheet_name='Network_Topology', index=False)
            
            for scenario in scenarios:
                ts_data = self.generate_time_series_data(days=7, scenario=scenario)
                ts_data.to_excel(writer, sheet_name=f'Load_{scenario}', index=False)
            
            pf_data.to_excel(writer, sheet_name='Power_Flow', index=False)
            
            # Add summary sheet
            summary_data = {
                'Metric': ['Total Nodes', 'Total Branches', 'Base Load (MW)', 'Peak Load (MW)', 'Data Points'],
                'Value': [33, 32, sum(self.base_loads.values()), 
                         sum(self.base_loads.values()) * 1.3, 7 * 24]
            }
            summary_df = pd.DataFrame(summary_data)
            summary_df.to_excel(writer, sheet_name='Summary', index=False)
        
        logger.info(f"IEEE 33-node data generated successfully")
        logger.info(f"Network data: {network_file}")
        logger.info(f"Time series files: {list(time_series_files.values())}")
        logger.info(f"Power flow data: {pf_file}")
        logger.info(f"Complete Excel file: {excel_file}")
        
        return {
            'network_file': str(network_file),
            'time_series_files': time_series_files,
            'power_flow_file': str(pf_file),
            'excel_file': str(excel_file)
        }


def generate_ieee33_data(output_dir: str = "data/raw") -> Dict[str, str]:
    """Generate complete IEEE 33-node system data."""
    generator = IEEE33Generator(seed=42)
    output_path = Path(output_dir)
    return generator.save_all_data(output_path)


if __name__ == "__main__":
    generate_ieee33_data()
