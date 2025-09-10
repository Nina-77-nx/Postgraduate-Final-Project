"""Configuration management module

Unified management of project configuration, avoiding hardcoded paths and parameters
"""

import os
import yaml
from pathlib import Path
from typing import Dict, Any, Optional
import logging


class Config:
    """Configuration management class
    
    Responsible for loading and managing project configuration files, providing unified configuration access interface
    """
    
    def __init__(self, config_path: Optional[str] = None):
        """Initialize configuration manager
        
        Args:
            config_path: Configuration file path, defaults to configs/config.yaml in project root directory
        """
        if config_path is None:
            # Get project root directory
            self.root_dir = Path(__file__).parent.parent.parent
            config_path = self.root_dir / "configs" / "config.yaml"
        else:
            config_path = Path(config_path)
            self.root_dir = config_path.parent.parent
            
        self.config_path = config_path
        self.config_data = self._load_config()
        
    def _load_config(self) -> Dict[str, Any]:
        """Load configuration file
        
        Returns:
            Configuration dictionary
            
        Raises:
            FileNotFoundError: Configuration file does not exist
            yaml.YAMLError: YAML format error
        """
        try:
            with open(self.config_path, 'r', encoding='utf-8') as file:
                config = yaml.safe_load(file)
                return config
        except FileNotFoundError:
            raise FileNotFoundError(f"Configuration file does not exist: {self.config_path}")
        except yaml.YAMLError as e:
            raise yaml.YAMLError(f"Configuration file format error: {e}")
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value
        
        Supports nested key-value access, such as 'data.raw_data_path'
        
        Args:
            key: Configuration key, supports dot-separated nested access
            default: Default value
            
        Returns:
            Configuration value
        """
        keys = key.split('.')
        value = self.config_data
        
        try:
            for k in keys:
                value = value[k]
            return value
        except (KeyError, TypeError):
            return default
    
    def get_data_path(self, data_type: str = "raw") -> Path:
        """Get data directory path
        
        Args:
            data_type: Data type (raw, processed, external)
            
        Returns:
            Data directory path
        """
        path_key = f"data.{data_type}_data_path"
        relative_path = self.get(path_key, f"data/{data_type}")
        return self.root_dir / relative_path
    
    def get_data_file_path(self, file_key: str, data_type: str = "raw") -> Path:
        """Get complete data file path
        
        Args:
            file_key: File configuration key name (such as 'main_data', 'timeseries_data')
            data_type: Data type (raw, processed, external)
            
        Returns:
            Complete data file path
        """
        filename = self.get(f"data.files.{file_key}")
        if filename is None:
            raise ValueError(f"File configuration not found: data.files.{file_key}")
        
        data_dir = self.get_data_path(data_type)
        return data_dir / filename
    
    def get_output_path(self, output_type: str) -> Path:
        """Get output directory path
        
        Args:
            output_type: Output type (figures, logs, results)
            
        Returns:
            Output directory path
        """
        path_key = f"output.{output_type}_path"
        relative_path = self.get(path_key, f"{output_type}")
        return self.root_dir / relative_path
    
    def ensure_directories(self) -> None:
        """Ensure all necessary directories exist"""
        directories = [
            self.get_data_path("raw"),
            self.get_data_path("processed"),
            self.get_data_path("external"),
            self.get_output_path("figures"),
            self.get_output_path("logs"),
            self.get_output_path("results"),
        ]
        
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
    
    def set_random_seed(self) -> None:
        """Set global random seed to ensure reproducible results"""
        import random
        import numpy as np
        
        seed = self.get("project.random_seed", 42)
        random.seed(seed)
        np.random.seed(seed)
        
        # If torch is available, also set torch's random seed
        try:
            import torch
            torch.manual_seed(seed)
            if torch.cuda.is_available():
                torch.cuda.manual_seed(seed)
                torch.cuda.manual_seed_all(seed)
        except ImportError:
            pass
    
    def __getitem__(self, key: str) -> Any:
        """Support dictionary-style access"""
        return self.get(key)
    
    def __repr__(self) -> str:
        return f"Config(config_path={self.config_path})"


# Global configuration instance
_global_config: Optional[Config] = None


def get_config(config_path: Optional[str] = None) -> Config:
    """Get global configuration instance
    
    Args:
        config_path: Configuration file path, only effective on first call
        
    Returns:
        Configuration instance
    """
    global _global_config
    
    if _global_config is None:
        _global_config = Config(config_path)
        _global_config.ensure_directories()
        _global_config.set_random_seed()
    
    return _global_config


def reset_config() -> None:
    """Reset global configuration instance, mainly used for testing"""
    global _global_config
    _global_config = None
