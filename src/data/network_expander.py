"""Network expansion and data augmentation module.

Expand the original small network data to larger, more realistic systems:
- Scale up the 5-node network to larger systems
- Add realistic load variations and patterns
- Generate multiple scenarios and time periods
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


class NetworkExpander:
    """Expand small network data to larger, more realistic systems."""
    
    def __init__(self, seed: int = 42):
        """Initialize expander with random seed."""
        self.seed = seed
        np.random.seed(seed)
        random.seed(seed)
    
    def expand_5_node_network(self, target_nodes: int = 20) -> Dict[str, pd.DataFrame]:
        """Expand the original 5-node network to a larger system."""
        logger.info(f"Expanding 5-node network to {target_nodes} nodes")
        
        # Original network structure
        original_branches = [(1, 2), (1, 3), (2, 3), (3, 4), (4, 5)]
        original_admittances = ['0,01-0,1i', '0,02-0,2i', '0,03-0,2i', '0,03-0,2i', '0,02-0,2i']
        
        # Expand network topology
        expanded_branches = []
        expanded_admittances = []
        
        # Keep original branches
        for i, (from_bus, to_bus) in enumerate(original_branches):
            expanded_branches.append((from_bus, to_bus))
            expanded_admittances.append(original_admittances[i])
        
        # Add new branches to expand the network
        for new_node in range(6, target_nodes + 1):
            # Connect to existing nodes randomly
            if new_node <= 10:
                # Connect to original nodes
                parent_node = random.choice([1, 2, 3, 4, 5])
            else:
                # Connect to recently added nodes
                parent_node = random.randint(6, new_node - 1)
            
            expanded_branches.append((parent_node, new_node))
            
            # Generate realistic admittance
            r = round(random.uniform(0.01, 0.1), 4)
            x = round(random.uniform(0.05, 0.3), 4)
            expanded_admittances.append(f"{r}-{x}i")
        
        # Create network data
        network_data = []
        for i, ((from_bus, to_bus), admittance) in enumerate(zip(expanded_branches, expanded_admittances)):
            network_data.append({
                'BUS i': from_bus,
                'BUS j': to_bus,
                'y': admittance
            })
        
        network_df = pd.DataFrame(network_data)
        
        # Generate expanded load data
        load_data = self.generate_expanded_load_data(target_nodes)
        
        return {
            'network': network_df,
            'load_train': load_data['train'],
            'load_test': load_data['test']
        }
    
    def generate_expanded_load_data(self, num_nodes: int, time_periods: int = 24) -> Dict[str, pd.DataFrame]:
        """Generate load data for expanded network."""
        logger.info(f"Generating load data for {num_nodes} nodes over {time_periods} periods")
        
        # Base load patterns (different for different node types)
        residential_pattern = np.array([
            0.6, 0.5, 0.4, 0.4, 0.4, 0.5, 0.7, 0.9, 1.0, 0.95, 0.9, 0.85,
            0.8, 0.75, 0.7, 0.65, 0.7, 0.8, 0.9, 1.0, 1.1, 1.0, 0.9, 0.7
        ])
        
        commercial_pattern = np.array([
            0.3, 0.2, 0.1, 0.1, 0.1, 0.2, 0.4, 0.7, 0.9, 1.0, 1.0, 1.0,
            1.0, 1.0, 1.0, 1.0, 0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3, 0.2
        ])
        
        industrial_pattern = np.array([
            0.8, 0.8, 0.8, 0.8, 0.8, 0.8, 0.9, 1.0, 1.0, 1.0, 1.0, 1.0,
            1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 0.9, 0.8
        ])
        
        # Assign node types
        node_types = []
        for i in range(1, num_nodes + 1):
            if i <= 5:
                # Original nodes - mixed types
                node_types.append(random.choice(['residential', 'commercial', 'industrial']))
            else:
                # New nodes - weighted by type
                node_types.append(random.choices(
                    ['residential', 'commercial', 'industrial'],
                    weights=[0.6, 0.3, 0.1]
                )[0])
        
        # Generate base loads for each node
        base_loads = {}
        for i in range(1, num_nodes + 1):
            node_type = node_types[i - 1]
            if node_type == 'residential':
                base_loads[i] = random.uniform(0.05, 0.3)
            elif node_type == 'commercial':
                base_loads[i] = random.uniform(0.2, 0.8)
            else:  # industrial
                base_loads[i] = random.uniform(0.5, 2.0)
        
        # Generate time series data
        train_data = []
        test_data = []
        
        # Training data (normal conditions)
        for t in range(time_periods):
            row = {'Time': t + 1}
            for node in range(1, num_nodes + 1):
                node_type = node_types[node - 1]
                base_load = base_loads[node]
                
                if node_type == 'residential':
                    pattern = residential_pattern
                elif node_type == 'commercial':
                    pattern = commercial_pattern
                else:
                    pattern = industrial_pattern
                
                load_factor = pattern[t % 24]
                # Add some randomness
                noise = np.random.normal(1.0, 0.1)
                load = base_load * load_factor * noise
                row[node] = max(0, load)
            
            train_data.append(row)
        
        # Test data (different conditions)
        for t in range(time_periods // 2):  # Shorter test period
            row = {'Time': t + 1}
            for node in range(1, num_nodes + 1):
                node_type = node_types[node - 1]
                base_load = base_loads[node]
                
                if node_type == 'residential':
                    pattern = residential_pattern
                elif node_type == 'commercial':
                    pattern = commercial_pattern
                else:
                    pattern = industrial_pattern
                
                load_factor = pattern[t % 24]
                # Add more variation for test data
                noise = np.random.normal(1.0, 0.15)
                load = base_load * load_factor * noise
                row[node] = max(0, load)
            
            test_data.append(row)
        
        return {
            'train': pd.DataFrame(train_data),
            'test': pd.DataFrame(test_data)
        }
    
    def generate_weather_data(self, time_periods: int = 24) -> pd.DataFrame:
        """Generate realistic weather data for load prediction."""
        logger.info(f"Generating weather data for {time_periods} periods")
        
        # Seasonal patterns
        base_temp = 20  # Base temperature in Celsius
        temp_variation = 10  # Daily temperature variation
        
        weather_data = []
        for t in range(time_periods):
            hour = t % 24
            
            # Daily temperature pattern (colder at night, warmer during day)
            if 6 <= hour <= 18:
                temp_factor = 1.0
            else:
                temp_factor = 0.7
            
            # Add seasonal variation
            seasonal_factor = 1.0 + 0.3 * np.sin(2 * np.pi * t / (24 * 7))  # Weekly cycle
            
            temperature = base_temp + temp_variation * temp_factor * seasonal_factor + np.random.normal(0, 2)
            
            # Humidity (inverse relationship with temperature)
            humidity = max(30, 100 - temperature * 2 + np.random.normal(0, 10))
            
            # Wind speed (higher during day)
            wind_speed = 5 + 5 * temp_factor + np.random.exponential(2)
            
            # Solar radiation (only during day)
            if 6 <= hour <= 18:
                solar_radiation = 800 * np.sin(np.pi * (hour - 6) / 12) + np.random.normal(0, 100)
            else:
                solar_radiation = 0
            
            weather_data.append({
                'Time': t + 1,
                'Temperature': round(temperature, 1),
                'Humidity': round(humidity, 1),
                'Wind_Speed': round(wind_speed, 1),
                'Solar_Radiation': round(max(0, solar_radiation), 1)
            })
        
        return pd.DataFrame(weather_data)
    
    def save_expanded_data(self, output_dir: Path, target_nodes: int = 20) -> Dict[str, str]:
        """Generate and save expanded network data."""
        output_dir = ensure_path(output_dir)
        
        # Generate expanded network
        expanded_data = self.expand_5_node_network(target_nodes)
        
        # Save network data
        network_file = output_dir / "Expanded_Network.csv"
        expanded_data['network'].to_csv(network_file, index=False)
        
        # Save load data
        train_file = output_dir / "Expanded_Load_Train.csv"
        test_file = output_dir / "Expanded_Load_Test.csv"
        expanded_data['load_train'].to_csv(train_file, index=False)
        expanded_data['load_test'].to_csv(test_file, index=False)
        
        # Generate and save weather data
        weather_data = self.generate_weather_data(24)
        weather_file = output_dir / "Weather_Data.csv"
        weather_data.to_csv(weather_file, index=False)
        
        # Create comprehensive Excel file
        excel_file = output_dir / "Expanded_Complete.xlsx"
        with pd.ExcelWriter(excel_file, engine='openpyxl') as writer:
            expanded_data['network'].to_excel(writer, sheet_name='Network_Topology', index=False)
            expanded_data['load_train'].to_excel(writer, sheet_name='Load_Train', index=False)
            expanded_data['load_test'].to_excel(writer, sheet_name='Load_Test', index=False)
            weather_data.to_excel(writer, sheet_name='Weather_Data', index=False)
            
            # Add summary
            summary_data = {
                'Metric': ['Total Nodes', 'Total Branches', 'Training Periods', 'Test Periods', 'Weather Variables'],
                'Value': [target_nodes, len(expanded_data['network']), 
                         len(expanded_data['load_train']), len(expanded_data['load_test']), 4]
            }
            summary_df = pd.DataFrame(summary_data)
            summary_df.to_excel(writer, sheet_name='Summary', index=False)
        
        logger.info(f"Expanded network data generated successfully")
        logger.info(f"Network: {network_file}")
        logger.info(f"Load train: {train_file}")
        logger.info(f"Load test: {test_file}")
        logger.info(f"Weather: {weather_file}")
        logger.info(f"Complete Excel: {excel_file}")
        
        return {
            'network_file': str(network_file),
            'load_train_file': str(train_file),
            'load_test_file': str(test_file),
            'weather_file': str(weather_file),
            'excel_file': str(excel_file)
        }


def expand_network_data(output_dir: str = "data/raw", target_nodes: int = 20) -> Dict[str, str]:
    """Expand network data to larger, more realistic systems."""
    expander = NetworkExpander(seed=42)
    output_path = Path(output_dir)
    return expander.save_expanded_data(output_path, target_nodes)


if __name__ == "__main__":
    expand_network_data()
