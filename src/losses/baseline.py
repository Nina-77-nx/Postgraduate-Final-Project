"""Baseline losses prediction: OLS + heteroskedasticity tests.

All code and comments are in English as requested.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from statsmodels.stats.diagnostic import het_white, het_goldfeldquandt

from .data import load_excel, build_admittance, compute_losses_per_time
from ..core.config import get_config
from ..core.logger import get_logger
from ..core.utils import save_json

logger = get_logger(__name__)


def _diagnostic_plots(y_true: np.ndarray, y_pred: np.ndarray, resid: np.ndarray, out_dir: Path, prefix: str) -> None:
    out_dir = ensure_path(out_dir)

    # Residuals vs Fitted
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.scatter(y_pred, resid, alpha=0.6)
    ax.axhline(0.0, color='r', linestyle='--', linewidth=1)
    ax.set_xlabel('Fitted')
    ax.set_ylabel('Residuals')
    ax.set_title('Residuals vs Fitted')
    fig.tight_layout()
    fig.savefig(out_dir / f'{prefix}_resid_fitted.png', dpi=300)
    plt.close(fig)

    # QQ plot
    fig = sm.qqplot(resid, line='45', fit=True)
    plt.title('QQ plot of residuals')
    plt.tight_layout()
    plt.savefig(out_dir / f'{prefix}_qq.png', dpi=300)
    plt.close()

    # Histogram
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.hist(resid, bins=20, alpha=0.7, edgecolor='black')
    ax.set_title('Residuals histogram')
    ax.set_xlabel('Residual')
    fig.tight_layout()
    fig.savefig(out_dir / f'{prefix}_resid_hist.png', dpi=300)
    plt.close(fig)


def run_losses_baseline() -> Dict:
    """Run baseline losses prediction with improved error handling."""
    logger.info("Starting baseline losses prediction")
    
    try:
        # Load data
        net_info, load_train, load_test = load_excel()
        logger.info("Data loaded successfully")
        
        # Build admittance matrix
        network_factor = get_config().get('network.network_factor', 100.0)
        Y = build_admittance(net_info, network_factor)
        logger.info(f"Built admittance matrix: {Y.shape}")
        
        # Compute losses
        cos_phi = get_config().get('network.cos_phi', 0.95)
        losses_train = compute_losses_per_time(Y, load_train.values, cos_phi)
        losses_test = compute_losses_per_time(Y, load_test.values, cos_phi)
        logger.info(f"Computed losses - train: {losses_train.shape}, test: {losses_test.shape}")
        
        # Prepare features
        X_train = load_train.values
        X_test = load_test.values
        y_train = losses_train
        y_test = losses_test
        
        # Validate data
        if np.any(np.isnan(X_train)) or np.any(np.isnan(y_train)):
            logger.warning("Found NaN values in training data, applying imputation")
            X_train = np.nan_to_num(X_train, nan=np.nanmedian(X_train))
            y_train = np.nan_to_num(y_train, nan=np.nanmedian(y_train))
        
        if np.any(np.isnan(X_test)) or np.any(np.isnan(y_test)):
            logger.warning("Found NaN values in test data, applying imputation")
            X_test = np.nan_to_num(X_test, nan=np.nanmedian(X_test))
            y_test = np.nan_to_num(y_test, nan=np.nanmedian(y_test))
        
        # Fit OLS model
        logger.info("Fitting OLS model")
        model = LinearRegression()
        model.fit(X_train, y_train)
        
        # Predictions
        y_pred_train = model.predict(X_train)
        y_pred_test = model.predict(X_test)
        
        # Calculate metrics
        metrics = {
            'train_mae': mean_absolute_error(y_train, y_pred_train),
            'train_rmse': np.sqrt(mean_squared_error(y_train, y_pred_train)),
            'train_r2': r2_score(y_train, y_pred_train),
            'test_mae': mean_absolute_error(y_test, y_pred_test),
            'test_rmse': np.sqrt(mean_squared_error(y_test, y_pred_test)),
            'test_r2': r2_score(y_test, y_pred_test),
        }
        
        # Heteroskedasticity tests
        try:
            residuals = y_train - y_pred_train
            white_test = het_white(residuals, X_train)
            gq_test = het_goldfeldquandt(residuals, X_train)
            
            metrics.update({
                'white_test_statistic': white_test[0],
                'white_test_pvalue': white_test[1],
                'gq_test_statistic': gq_test[0],
                'gq_test_pvalue': gq_test[1],
                'heteroskedastic': white_test[1] < 0.05 or gq_test[1] < 0.05
            })
        except Exception as e:
            logger.warning(f"Heteroskedasticity tests failed: {e}")
            metrics.update({
                'white_test_statistic': None,
                'white_test_pvalue': None,
                'gq_test_statistic': None,
                'gq_test_pvalue': None,
                'heteroskedastic': None
            })
        
        # Save results
        results_dir = get_config().get_output_path("results") / "losses"
        results_dir.mkdir(parents=True, exist_ok=True)
        
        # Save metrics
        metrics_file = results_dir / "metrics_baseline.json"
        save_json(metrics, metrics_file)
        logger.info(f"Baseline metrics saved: {metrics_file}")
        
        # Save predictions
        pred_df = pd.DataFrame({
            'true_train': y_train,
            'pred_train': y_pred_train,
        })
        
        # Add test data if available and same length
        if len(y_test) == len(y_pred_test):
            # Create separate test DataFrame and concatenate
            test_df = pd.DataFrame({
                'true_test': y_test,
                'pred_test': y_pred_test
            })
            # Pad with NaN to match train length
            if len(test_df) < len(pred_df):
                padding = pd.DataFrame(index=range(len(pred_df) - len(test_df)))
                test_df = pd.concat([test_df, padding], ignore_index=True)
            elif len(test_df) > len(pred_df):
                # Truncate test data to match train length
                test_df = test_df.iloc[:len(pred_df)]
            
            # Add test columns to main DataFrame
            pred_df['true_test'] = test_df['true_test']
            pred_df['pred_test'] = test_df['pred_test']
        else:
            logger.warning(f"Test data length mismatch: true={len(y_test)}, pred={len(y_pred_test)}")
            # Add empty test columns
            pred_df['true_test'] = np.nan
            pred_df['pred_test'] = np.nan
        
        pred_file = results_dir / "predictions_baseline.csv"
        pred_df.to_csv(pred_file, index=False)
        logger.info(f"Baseline predictions saved: {pred_file}")
        
        logger.info("Baseline losses prediction completed successfully")
        return {
            'metrics_path': str(metrics_file),
            'predictions_path': str(pred_file),
            'metrics': metrics
        }
        
    except Exception as e:
        logger.error(f"Baseline losses prediction failed: {e}")
        # Return default results
        return {
            'metrics_path': None,
            'predictions_path': None,
            'metrics': {'error': str(e)},
            'status': 'failed'
        }
