"""Logging management module

Unified management of project log output, supports file and console output
"""

import logging
import sys
from pathlib import Path
from typing import Optional
from datetime import datetime

from .config import get_config


def setup_logger(
    name: str = "smart_grid", 
    config_override: Optional[dict] = None
) -> logging.Logger:
    """Set up project logger
    
    Args:
        name: Logger name
        config_override: Configuration override parameters
        
    Returns:
        Configured logger
    """
    config = get_config()
    
    # Get logging configuration
    log_level = config.get("output.log_level", "INFO")
    log_format = config.get(
        "output.log_format", 
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
    
    # Apply configuration override
    if config_override:
        log_level = config_override.get("log_level", log_level)
        log_format = config_override.get("log_format", log_format)
    
    # Create logger
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, log_level.upper()))
    
    # Avoid duplicate handler addition
    if logger.handlers:
        return logger
    
    # Create formatter
    formatter = logging.Formatter(log_format)
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # File handler
    log_dir = config.get_output_path("logs")
    log_dir.mkdir(parents=True, exist_ok=True)
    
    # Create log file by date
    log_filename = f"{name}_{datetime.now().strftime('%Y%m%d')}.log"
    log_file = log_dir / log_filename
    
    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setLevel(getattr(logging, log_level.upper()))
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    
    return logger


def get_logger(name: str = "smart_grid") -> logging.Logger:
    """Get logger instance
    
    Args:
        name: Logger name
        
    Returns:
        Logger instance
    """
    logger = logging.getLogger(name)
    if not logger.handlers:
        logger = setup_logger(name)
    return logger


class LoggerMixin:
    """Logger mixin class
    
    Provides logging functionality for other classes
    """
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.logger = get_logger(self.__class__.__name__)
    
    def log_info(self, message: str) -> None:
        """Log info message"""
        self.logger.info(message)
    
    def log_warning(self, message: str) -> None:
        """Log warning message"""
        self.logger.warning(message)
    
    def log_error(self, message: str) -> None:
        """Log error message"""
        self.logger.error(message)
    
    def log_debug(self, message: str) -> None:
        """Log debug message"""
        self.logger.debug(message)
