"""Dispatch data loader module"""

import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from datetime import datetime, timedelta

from ..core.config import get_config
from ..core.logger import get_logger
from ..core.utils import ensure_path

logger = get_logger(__name__)


class DispatchDataLoader:
    """Dispatch data loader"""
    
    def __init__(self, config=None):
        self.config = config or get_config()
        self.logger = get_logger(self.__class__.__name__)
        
    def load_forecast_data(self, forecast_file: str) -> pd.DataFrame:
        """Load T8 prediction result data"""
        try:
            forecast_path = Path(forecast_file)
            if not forecast_path.exists():
                raise FileNotFoundError(f"Forecast file not found: {forecast_file}")
            
            df = pd.read_csv(forecast_path)
            self.logger.info(f"Successfully loaded forecast data: {forecast_file}, shape: {df.shape}")
            
            df = self._validate_forecast_data(df)
            return df
            
        except Exception as e:
            self.logger.error(f"Failed to load forecast data: {e}")
            raise
    
    def _validate_forecast_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """Validate and preprocess forecast data"""
        required_columns = ['timestamp', 'load_forecast']
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            raise ValueError(f"Forecast data missing required columns: {missing_columns}")
        
        if 'timestamp' in df.columns:
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            df = df.sort_values('timestamp').reset_index(drop=True)
        
        numeric_columns = df.select_dtypes(include=[np.number]).columns
        for col in numeric_columns:
            if df[col].isnull().any():
                self.logger.warning(f"Column {col} has missing values, using forward fill")
                df[col] = df[col].fillna(method='ffill').fillna(method='bfill')
        
        return df
    
    def create_generator_data(self) -> Dict[str, Dict]:
        """Create generator unit data"""
        generators = {
            'thermal_1': {
                'type': 'thermal',
                'capacity_min': 50,
                'capacity_max': 200,
                'cost_coefficient': 45,
                'ramp_up': 20,
                'ramp_down': 20,
                'startup_cost': 1000,
                'shutdown_cost': 500
            },
            'thermal_2': {
                'type': 'thermal',
                'capacity_min': 30,
                'capacity_max': 150,
                'cost_coefficient': 50,
                'ramp_up': 15,
                'ramp_down': 15,
                'startup_cost': 800,
                'shutdown_cost': 400
            },
            'renewable_1': {
                'type': 'renewable',
                'capacity_min': 0,
                'capacity_max': 100,
                'cost_coefficient': 5,
                'ramp_up': 50,
                'ramp_down': 50,
                'startup_cost': 0,
                'shutdown_cost': 0
            }
        }
        
        self.logger.info(f"Created {len(generators)} generator units")
        return generators
    
    def create_storage_data(self) -> Dict[str, Dict]:
        """Create energy storage system data"""
        storage = {
            'battery_1': {
                'capacity': 50,
                'power_max': 25,
                'efficiency': 0.9,
                'soc_min': 0.1,
                'soc_max': 0.9,
                'soc_initial': 0.5,
                'cost_coefficient': 10
            }
        }
        
        self.logger.info(f"Created {len(storage)} energy storage systems")
        return storage
    
    def create_dispatch_scenario(
        self, 
        forecast_df: pd.DataFrame,
        horizon: int = 24
    ) -> Dict:
        """Create dispatch scenario data"""
        if len(forecast_df) < horizon:
            self.logger.warning(f"Forecast data length ({len(forecast_df)}) is less than dispatch horizon ({horizon})")
            horizon = len(forecast_df)
        
        scenario_data = forecast_df.head(horizon).copy()
        
        scenario = {
            'time_horizon': horizon,
            'time_periods': list(range(horizon)),
            'load_forecast': scenario_data['load_forecast'].values,
            'renewable_forecast': scenario_data.get('renewable_forecast', np.zeros(horizon)),
            'timestamps': scenario_data['timestamp'].values,
            'generators': self.create_generator_data(),
            'storage': self.create_storage_data(),
            'cost_parameters': {
                'load_shedding_cost': 1000,
                'renewable_curtailment_cost': 50,
                'deviation_penalty': 100
            }
        }
        
        self.logger.info(f"Created dispatch scenario: {horizon} hours")
        return scenario


def create_sample_forecast_data(
    horizon: int = 24,
    output_path: Optional[str] = None
) -> pd.DataFrame:
    """Create sample forecast data for testing"""
    start_time = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    timestamps = [start_time + timedelta(hours=i) for i in range(horizon)]
    
    base_load = 150
    load_pattern = np.array([
        0.7, 0.65, 0.6, 0.6, 0.65, 0.75,
        0.85, 0.95, 1.0, 1.05, 1.1, 1.15,
        1.2, 1.25, 1.3, 1.25, 1.2, 1.15,
        1.1, 1.05, 1.0, 0.95, 0.85, 0.75
    ])
    
    if horizon <= 24:
        load_pattern = load_pattern[:horizon]
    else:
        repeats = horizon // 24 + 1
        load_pattern = np.tile(load_pattern, repeats)[:horizon]
    
    noise = np.random.normal(0, 0.05, horizon)
    load_forecast = base_load * load_pattern * (1 + noise)
    renewable_forecast = np.random.uniform(20, 80, horizon)
    
    df = pd.DataFrame({
        'timestamp': timestamps,
        'load_forecast': load_forecast,
        'renewable_forecast': renewable_forecast
    })
    
    if output_path:
        output_path = ensure_path(output_path)
        df.to_csv(output_path, index=False)
        logger.info(f"Sample forecast data saved: {output_path}")
    
    return df
