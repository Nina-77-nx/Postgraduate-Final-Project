"""Common utility functions module

Provides commonly used utility functions for the project
"""

import json
import pickle
from pathlib import Path
from typing import Any, Dict, List, Optional, Union
import pandas as pd
import numpy as np
from datetime import datetime

from .config import get_config
from .logger import get_logger

logger = get_logger(__name__)


def ensure_path(path: Union[str, Path]) -> Path:
    """Ensure path exists
    
    Args:
        path: File or directory path
        
    Returns:
        Path object
    """
    path = Path(path)
    if not path.suffix:  # Is directory
        path.mkdir(parents=True, exist_ok=True)
    else:  # Is file, create parent directory
        path.parent.mkdir(parents=True, exist_ok=True)
    return path


def save_json(data: Dict[str, Any], filepath: Union[str, Path]) -> None:
    """Save data as JSON file
    
    Args:
        data: Data to save
        filepath: File path
    """
    filepath = ensure_path(filepath)
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False, default=str)
    logger.info(f"JSON file saved: {filepath}")


def load_json(filepath: Union[str, Path]) -> Dict[str, Any]:
    """Load JSON file
    
    Args:
        filepath: File path
        
    Returns:
        Loaded data
    """
    filepath = Path(filepath)
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)
    logger.info(f"JSON file loaded: {filepath}")
    return data


def save_pickle(data: Any, filepath: Union[str, Path]) -> None:
    """Save data as pickle file
    
    Args:
        data: Data to save
        filepath: File path
    """
    filepath = ensure_path(filepath)
    with open(filepath, 'wb') as f:
        pickle.dump(data, f)
    logger.info(f"Pickle file saved: {filepath}")


def load_pickle(filepath: Union[str, Path]) -> Any:
    """Load pickle file
    
    Args:
        filepath: File path
        
    Returns:
        Loaded data
    """
    filepath = Path(filepath)
    with open(filepath, 'rb') as f:
        data = pickle.load(f)
    logger.info(f"Pickle file loaded: {filepath}")
    return data


def get_timestamp() -> str:
    """Get current timestamp string
    
    Returns:
        Formatted timestamp string
    """
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def create_experiment_dir(experiment_name: str) -> Path:
    """Create experiment directory
    
    Args:
        experiment_name: Experiment name
        
    Returns:
        Experiment directory path
    """
    config = get_config()
    results_dir = config.get_output_path("results")
    
    timestamp = get_timestamp()
    exp_dir = results_dir / f"{experiment_name}_{timestamp}"
    exp_dir.mkdir(parents=True, exist_ok=True)
    
    logger.info(f"Experiment directory created: {exp_dir}")
    return exp_dir


def validate_data_file(filepath: Union[str, Path], required_sheets: Optional[List[str]] = None) -> bool:
    """Validate if data file is valid
    
    Args:
        filepath: Data file path
        required_sheets: Required sheet names list (for Excel files)
        
    Returns:
        Whether file is valid
    """
    filepath = Path(filepath)
    
    if not filepath.exists():
        logger.error(f"Data file does not exist: {filepath}")
        return False
    
    if filepath.suffix in ['.xlsx', '.xls']:
        try:
            excel_file = pd.ExcelFile(filepath)
            available_sheets = excel_file.sheet_names
            
            if required_sheets:
                missing_sheets = set(required_sheets) - set(available_sheets)
                if missing_sheets:
                    logger.error(f"Excel file missing sheets: {missing_sheets}")
                    return False
            
            logger.info(f"Excel file validation passed: {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"Excel file read failed: {e}")
            return False
    
    elif filepath.suffix == '.csv':
        try:
            pd.read_csv(filepath, nrows=1)  # Only read first row to validate format
            logger.info(f"CSV file validation passed: {filepath}")
            return True
        except Exception as e:
            logger.error(f"CSV file read failed: {e}")
            return False
    
    return True


def calculate_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, float]:
    """Calculate regression evaluation metrics
    
    Args:
        y_true: True values
        y_pred: Predicted values
        
    Returns:
        Evaluation metrics dictionary
    """
    from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
    
    # Basic metrics
    mae = mean_absolute_error(y_true, y_pred)
    mse = mean_squared_error(y_true, y_pred)
    rmse = np.sqrt(mse)
    r2 = r2_score(y_true, y_pred)
    
    # MAPE - Mean Absolute Percentage Error
    mask = y_true != 0  # Avoid division by zero
    mape = np.mean(np.abs((y_true[mask] - y_pred[mask]) / y_true[mask])) * 100
    
    metrics = {
        'MAE': float(mae),
        'MSE': float(mse), 
        'RMSE': float(rmse),
        'R2': float(r2),
        'MAPE': float(mape)
    }
    
    return metrics


def format_metrics(metrics: Dict[str, float]) -> str:
    """Format metrics output
    
    Args:
        metrics: Metrics dictionary
        
    Returns:
        Formatted metrics string
    """
    formatted = []
    for key, value in metrics.items():
        if key == 'MAPE':
            formatted.append(f"{key}: {value:.2f}%")
        else:
            formatted.append(f"{key}: {value:.4f}")
    return " | ".join(formatted)


def set_global_random_seed(seed: int = 42) -> None:
    """Set global random seed
    
    Args:
        seed: Random seed value
    """
    import random
    
    random.seed(seed)
    np.random.seed(seed)
    
    # PyTorch
    try:
        import torch
        torch.manual_seed(seed)
        if torch.cuda.is_available():
            torch.cuda.manual_seed(seed)
            torch.cuda.manual_seed_all(seed)
            torch.backends.cudnn.deterministic = True
            torch.backends.cudnn.benchmark = False
    except ImportError:
        pass
    
    logger.info(f"Global random seed set: {seed}")


def memory_usage() -> str:
    """Get current memory usage
    
    Returns:
        Memory usage string
    """
    import psutil
    import os
    
    process = psutil.Process(os.getpid())
    memory_mb = process.memory_info().rss / 1024 / 1024
    return f"Memory usage: {memory_mb:.1f} MB"
