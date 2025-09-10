"""Data completion script for smart grid project."""

import sys
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent.parent.parent))

from src.data.ieee33_generator import generate_ieee33_data
from src.data.network_expander import expand_network_data
from src.core.logger import get_logger

logger = get_logger(__name__)


def complete_all_data(output_dir: str = "data/raw"):
    """Generate all missing and expanded data."""
    logger.info("Starting data completion process")
    
    try:
        # Generate IEEE 33-node data
        logger.info("Generating IEEE 33-node data...")
        ieee_results = generate_ieee33_data(output_dir)
        
        # Expand network data
        logger.info("Expanding network data...")
        expanded_results = expand_network_data(output_dir, target_nodes=25)
        
        logger.info("Data completion finished successfully!")
        return {
            'ieee33': ieee_results,
            'expanded': expanded_results
        }
        
    except Exception as e:
        logger.error(f"Data completion failed: {e}")
        raise


if __name__ == "__main__":
    complete_all_data()
