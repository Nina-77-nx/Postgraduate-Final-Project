"""Smoke tests - Verify basic functionality availability

Ensure project infrastructure works normally
"""

import sys
import pytest
from pathlib import Path

# Add src to Python path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))


class TestImports:
    """Test basic import functionality"""
    
    def test_core_imports(self):
        """Test core module imports"""
        try:
            from src.core.config import Config, get_config
            from src.core.logger import get_logger, setup_logger
            from src.core.utils import ensure_path, calculate_metrics
            assert True, "Core module import successful"
        except ImportError as e:
            pytest.fail(f"Core module import failed: {e}")
    
    def test_required_libraries(self):
        """Test required library imports"""
        required_libs = [
            "pandas",
            "numpy", 
            "matplotlib",
            "scipy",
            "sklearn",
            "yaml"
        ]
        
        for lib in required_libs:
            try:
                __import__(lib)
            except ImportError:
                pytest.fail(f"Required library {lib} import failed")


class TestConfig:
    """Test configuration management functionality"""
    
    def test_config_loading(self):
        """Test configuration file loading"""
        from src.core.config import get_config
        
        config = get_config()
        assert config is not None, "Configuration object should not be None"
        assert hasattr(config, 'config_data'), "Configuration object should have config_data attribute"
    
    def test_config_basic_access(self):
        """Test basic configuration access"""
        from src.core.config import get_config
        
        config = get_config()
        
        # Test basic configuration items
        project_name = config.get("project.name")
        assert project_name is not None, "Project name should not be None"
        
        random_seed = config.get("project.random_seed", 42)
        assert isinstance(random_seed, int), "Random seed should be integer"
        
        # Test default values
        non_existent = config.get("non.existent.key", "default")
        assert non_existent == "default", "Default value return error"
    
    def test_path_methods(self):
        """Test path-related methods"""
        from src.core.config import get_config
        
        config = get_config()
        
        # Test data paths
        raw_path = config.get_data_path("raw")
        assert isinstance(raw_path, Path), "Should return Path object"
        
        # Test output paths
        logs_path = config.get_output_path("logs")
        assert isinstance(logs_path, Path), "Should return Path object"


class TestLogger:
    """Test logging functionality"""
    
    def test_logger_creation(self):
        """Test logger creation"""
        from src.core.logger import get_logger, setup_logger
        
        logger = get_logger("test")
        assert logger is not None, "Logger should not be None"
        assert hasattr(logger, 'info'), "Logger should have info method"
        assert hasattr(logger, 'error'), "Logger should have error method"
    
    def test_logger_output(self):
        """Test log output (no content validation, only verify no errors)"""
        from src.core.logger import get_logger
        
        logger = get_logger("test")
        
        # These calls should not throw exceptions
        try:
            logger.info("Test info log")
            logger.warning("Test warning log") 
            logger.error("Test error log")
            assert True, "Log output normal"
        except Exception as e:
            pytest.fail(f"Log output failed: {e}")


class TestUtils:
    """Test utility functions"""
    
    def test_ensure_path(self):
        """Test path ensure functionality"""
        from src.core.utils import ensure_path
        import tempfile
        
        with tempfile.TemporaryDirectory() as temp_dir:
            test_path = Path(temp_dir) / "test_subdir"
            result = ensure_path(test_path)
            
            assert isinstance(result, Path), "Should return Path object"
            assert result.exists(), "Directory should be created"
    
    def test_calculate_metrics(self):
        """Test metrics calculation functionality"""
        from src.core.utils import calculate_metrics
        import numpy as np
        
        # Create test data
        y_true = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
        y_pred = np.array([1.1, 1.9, 3.1, 3.9, 5.1])
        
        metrics = calculate_metrics(y_true, y_pred)
        
        assert isinstance(metrics, dict), "Should return dictionary"
        assert 'MAE' in metrics, "Should contain MAE metric"
        assert 'RMSE' in metrics, "Should contain RMSE metric"
        assert 'R2' in metrics, "Should contain R2 metric"
        assert 'MAPE' in metrics, "Should contain MAPE metric"
        
        # Verify metric value reasonableness
        assert 0 <= metrics['MAE'] <= 1, "MAE value should be within reasonable range"
        assert 0 <= metrics['R2'] <= 1, "R2 value should be between 0-1"
    
    def test_random_seed(self):
        """Test random seed setting"""
        from src.core.utils import set_global_random_seed
        import numpy as np
        
        # Set seed and generate random numbers
        set_global_random_seed(42)
        random_1 = np.random.random(5)
        
        # Reset same seed
        set_global_random_seed(42)
        random_2 = np.random.random(5)
        
        # Should produce same random numbers
        np.testing.assert_array_equal(random_1, random_2, 
                                    err_msg="Same seed should produce same random numbers")


class TestMainEntry:
    """Test main entry functionality"""
    
    def test_main_import(self):
        """Test main.py can be imported"""
        try:
            import main
            assert hasattr(main, 'main'), "main.py should have main function"
            assert hasattr(main, 'validate_environment'), "Should have environment validation function"
        except ImportError as e:
            pytest.fail(f"main.py import failed: {e}")


if __name__ == "__main__":
    # Run tests directly
    pytest.main([__file__, "-v"])
