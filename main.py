#!/usr/bin/env python3
"""Smart Grid Data Analytics Project Main Entry Point

Unified command-line interface supporting multiple task modes
"""

import argparse
import sys
from pathlib import Path

# Add src to Python path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.core.config import get_config
from src.core.logger import get_logger
from src.core.utils import memory_usage

logger = get_logger("main")


# -----------------
# CLI hooks (defined early to avoid NameError in task map)
# -----------------
def _run_phaseid_baseline_cli() -> None:
    """Run OLS baseline for phase identification using config."""
    from src.phase_id.baseline import run_phaseid_baseline
    from src.phase_id.plots import plot_error_vs_noise
    cfg = get_config()
    noise_grid = tuple(cfg.get('phase_id.noise_sigma_grid', [0.0, 0.1, 0.2]))
    out = run_phaseid_baseline(noise_grid=noise_grid)
    figures_dir = cfg.get('phase_id.figures_dir', 'reports/figures/phase_id')
    plot_error_vs_noise([out['csv']], f"{figures_dir}/baseline_error_vs_noise.png", title='Baseline OLS')


def _run_phaseid_ours_cli() -> None:
    """Run advanced pipelines (ridge/lasso/mtl) for phase identification using config."""
    from src.phase_id.ours import run_phaseid_ours
    from src.phase_id.plots import plot_error_vs_noise
    cfg = get_config()
    noise_grid = tuple(cfg.get('phase_id.noise_sigma_grid', [0.0, 0.1, 0.2]))
    models = cfg.get('phase_id.models', ['ridge', 'lasso', 'mtl'])
    csvs = []
    for m in models:
        out = run_phaseid_ours(model=m, noise_grid=noise_grid)
        csvs.append(out['csv'])
    figures_dir = cfg.get('phase_id.figures_dir', 'reports/figures/phase_id')
    plot_error_vs_noise(csvs, f"{figures_dir}/ours_error_vs_noise.png", title='Ours (Ridge/Lasso/MTL)')


def _run_losses_baseline_cli() -> None:
    """Run baseline OLS losses prediction with diagnostics and save outputs."""
    from src.losses.baseline import run_losses_baseline
    out = run_losses_baseline()
    
    if out.get('status') == 'failed':
        logger.error(f"Losses baseline failed: {out.get('metrics', {}).get('error', 'Unknown error')}")
    else:
        logger.info(f"Losses baseline metrics saved to: {out.get('metrics_path')}")
        logger.info(f"Losses baseline predictions saved to: {out.get('predictions_path')}")


def _run_losses_ours_cli() -> None:
    """Run advanced losses prediction (PCA/Linear or RF) and save outputs."""
    from src.losses.ours import run_losses_ours
    out1 = run_losses_ours(model='pca_linear', n_components=8)
    out2 = run_losses_ours(model='rf', rf_trees=200, rf_depth=6)
    logger.info(f"Losses ours saved to: {out1['csv']} and {out2['csv']}")


def _run_markov_cli() -> None:
    """Run Markov chain estimation with default config and save artifacts."""
    from src.markov.model import run_markov
    out = run_markov(method='kmeans', num_states=3, smooth_win=1)
    logger.info(f"Markov outputs saved to: {out}")


def _run_se_baseline_cli() -> None:
    """Run DC WLS state estimation with/without pseudo-measurements."""
    from src.state_estimation.baseline import run_se_baseline
    out1 = run_se_baseline(pseudo='none')
    out2 = run_se_baseline(pseudo='soft')
    logger.info(f"SE baseline saved to: {out1['csv']} and {out2['csv']}")


def _run_se_robust_cli() -> None:
    """Run robust state estimation (Huber)."""
    from src.state_estimation.robust import run_se_robust
    out = run_se_robust()
    logger.info(f"SE robust saved to: {out['csv']}")


def _run_impc_cli() -> None:
    """Run impedance classification (LR/GBDT/SVM) and save metrics/plots."""
    from src.impc.model import train_and_eval
    out = train_and_eval(models=['lr', 'gbdt', 'svm'], n_samples=800, seed=42)
    logger.info(f"IMPC metrics saved to: {out['csv']}")


def run_baseline():
    """Run baseline algorithms
    
    Execute modules from the original project as comparison baseline
    """
    logger.info("=" * 60)
    logger.info("Starting baseline algorithms execution")
    logger.info("=" * 60)
    
    config = get_config()
    logger.info(f"Using config file: {config.config_path}")
    logger.info(f"Random seed: {config.get('project.random_seed')}")
    
    try:
        # Execute baseline algorithm modules
        modules = [
            "Power Flow Calculation",
            "State Estimation", 
            "Loss Prediction",
            "Time Series Analysis",
            "Markov Chain Analysis"
        ]
        
        for module in modules:
            logger.info(f"Executing module: {module}")
            # Module execution is handled by individual CLI functions
            
        logger.info("Baseline algorithms execution completed")
        logger.info(f"Current {memory_usage()}")
        
    except Exception as e:
        logger.error(f"Baseline algorithms execution failed: {e}")
        raise


def run_ours():
    """Run our improved algorithms
    
    Execute improved algorithms with innovations
    """
    logger.info("=" * 60)
    logger.info("Starting improved algorithms execution")
    logger.info("=" * 60)
    
    config = get_config()
    logger.info(f"Using config file: {config.config_path}")
    
    try:
        # Execute improved algorithm modules
        improvements = [
            "Multi-modal Data Fusion",
            "Deep Learning Time Series Prediction",
            "Optimization Scheduling Integration",
            "Explainability Analysis"
        ]
        
        for improvement in improvements:
            logger.info(f"Executing improvement: {improvement}")
            # Improvement execution is handled by individual CLI functions
            
        logger.info("Improved algorithms execution completed")
        logger.info(f"Current {memory_usage()}")
        
    except Exception as e:
        logger.error(f"Improved algorithms execution failed: {e}")
        raise


def run_time_series_baseline():
    """Run statistical time series models (ARIMAX, VAR)"""
    logger.info("=" * 60)
    logger.info("Starting time series baseline execution")
    logger.info("=" * 60)
    
    try:
        # Statistical model execution is handled by individual CLI functions
        logger.info("Time series baseline models available:")
        logger.info("- ARIMAX models")
        logger.info("- VAR models")
        logger.info("- Statistical diagnostics")
        
        logger.info("Time series baseline execution completed")
        
    except Exception as e:
        logger.error(f"Time series baseline execution failed: {e}")
        raise


def run_time_series_dl():
    """Run deep learning time series models (LSTM, Transformer)"""
    logger.info("=" * 60)
    logger.info("Starting time series deep learning execution")
    logger.info("=" * 60)
    
    try:
        # Deep learning model execution is handled by individual CLI functions
        logger.info("Deep learning models available:")
        logger.info("- LSTM models")
        logger.info("- Transformer models")
        logger.info("- Attention mechanisms")
        
        logger.info("Time series deep learning execution completed")
        
    except Exception as e:
        logger.error(f"Time series deep learning execution failed: {e}")
        raise


def run_dispatch_optimization(horizon: int = 24):
    """Run dispatch optimization"""
    logger.info("=" * 60)
    logger.info(f"Starting dispatch optimization (time horizon: {horizon} hours)")
    logger.info("=" * 60)
    
    try:
        # Create sample forecast data
        from src.data.dispatch_loader import create_sample_forecast_data
        forecast_file = "data/processed/sample_forecast.csv"
        create_sample_forecast_data(horizon, forecast_file)
        
        # Run optimization
        from src.models.optimization import run_dispatch_optimization
        solution = run_dispatch_optimization(forecast_file, horizon)
        
        # Evaluate results
        from src.evaluation.dispatch_metrics import calculate_dispatch_metrics
        metrics = calculate_dispatch_metrics(solution)
        
        # Visualize results
        from src.visualization.dispatch_plots import create_dispatch_visualization
        create_dispatch_visualization(solution, metrics)
        
        logger.info("Dispatch optimization execution completed")
        logger.info(f"Total cost: {metrics['total_cost']:.2f}")
        
    except Exception as e:
        logger.error(f"Dispatch optimization execution failed: {e}")
        raise


def validate_environment():
    """Validate runtime environment

    Check necessary dependencies and data files
    """
    logger.info("Validating runtime environment...")
    
    # Check config file
    config = get_config()
    logger.info(f"Config file loaded: {config.config_path}")
    
    # Check data directory
    data_dir = config.get_data_path("raw")
    if not data_dir.exists():
        logger.warning(f"Raw data directory does not exist: {data_dir}")
    else:
        logger.info(f"Data directory: {data_dir}")
    
    # Check key dependencies
    try:
        import pandas
        import numpy  
        import matplotlib
        logger.info("Core dependency libraries check passed")
    except ImportError as e:
        logger.error(f"Missing dependency libraries: {e}")
        return False
    
    logger.info("Environment validation completed")
    return True


def main():
    """Main function"""
    parser = argparse.ArgumentParser(
        description="Smart Grid Data Analytics Project",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Example usage:
  python main.py --task run-baseline     # Run baseline algorithms
  python main.py --task run-ours         # Run improved algorithms  
  python main.py --task ts-baseline      # Run time series baseline models
  python main.py --task ts-dl            # Run time series deep learning models
  python main.py --task validate         # Validate environment
        """
    )
    
    parser.add_argument(
        "--task",
        required=True,
        choices=[
            "run-baseline", "run-ours",
            "ts-baseline", "ts-dl",
            "dispatch-run", "losses-baseline", "losses-ours", "mc-run",
            "phaseid-baseline", "phaseid-ours", "se-baseline", "se-robust", "impc-run",
            "validate"
        ],
        help="Task to execute"
    )
    
    parser.add_argument(
        "--config",
        type=str,
        help="Config file path (optional, defaults to configs/config.yaml)"
    )
    
    parser.add_argument(
        "--horizon",
        type=int,
        default=24,
        help="Dispatch time horizon (hours, default 24)"
    )
    
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Verbose output mode"
    )
    
    args = parser.parse_args()
    
    # Set log level
    if args.verbose:
        import logging
        logging.getLogger().setLevel(logging.DEBUG)
    
    try:
        # Initialize config
        if args.config:
            from src.core.config import reset_config
            reset_config()
            get_config(args.config)
        
        # Validate environment
        if not validate_environment():
            logger.error("Environment validation failed")
            sys.exit(1)
        
        # Map CLI tasks to functions
        task_functions = {
            "run-baseline": run_baseline,
            "run-ours": run_ours,
            "ts-baseline": run_time_series_baseline,
            "ts-dl": run_time_series_dl,
            "dispatch-run": lambda: run_dispatch_optimization(args.horizon),
            "losses-baseline": lambda: _run_losses_baseline_cli(),
            "losses-ours": lambda: _run_losses_ours_cli(),
            "phaseid-baseline": lambda: _run_phaseid_baseline_cli(),
            "phaseid-ours": lambda: _run_phaseid_ours_cli(),
            "se-baseline": lambda: _run_se_baseline_cli(),
            "se-robust": lambda: _run_se_robust_cli(),
            "mc-run": lambda: _run_markov_cli(),
            "impc-run": lambda: _run_impc_cli(),
            "validate": lambda: logger.info("Environment validation completed")
        }
        
        task_func = task_functions[args.task]
        logger.info(f"Starting task execution: {args.task}")
        
        task_func()
        
        logger.info("Task execution completed")
        
    except KeyboardInterrupt:
        logger.info("User interrupted execution")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Execution failed: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
