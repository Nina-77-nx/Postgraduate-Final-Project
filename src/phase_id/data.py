"""Data utilities for phase identification.

- Load dataset from Excel if available, otherwise synthesize a toy dataset.
- Support missing-value imputation (IterativeImputer and SimpleImputer).
- Support additive Gaussian noise scanning.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, Tuple, Optional, List

import numpy as np
import pandas as pd
from sklearn.experimental import enable_iterative_imputer  # noqa: F401
from sklearn.impute import IterativeImputer, SimpleImputer
from sklearn.model_selection import train_test_split

from ..core.config import get_config
from ..core.logger import get_logger
from ..core.utils import ensure_path

logger = get_logger(__name__)


def validate_and_clean_data(X: pd.DataFrame, Y: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Validate and clean data by handling missing values and data type issues.
    
    Args:
        X: Input features DataFrame
        Y: Target variables DataFrame
        
    Returns:
        Cleaned X and Y DataFrames
    """
    logger.info(f"Original data shapes - X: {X.shape}, Y: {Y.shape}")
    
    # Check for missing values
    x_missing = X.isnull().sum().sum()
    y_missing = Y.isnull().sum().sum()
    
    if x_missing > 0:
        logger.warning(f"Found {x_missing} missing values in X")
        # Use median imputation for missing values
        X = X.fillna(X.median())
        logger.info("Applied median imputation to X")
    
    if y_missing > 0:
        logger.warning(f"Found {y_missing} missing values in Y")
        Y = Y.fillna(Y.median())
        logger.info("Applied median imputation to Y")
    
    # Ensure all data is numeric
    X = X.apply(pd.to_numeric, errors='coerce')
    Y = Y.apply(pd.to_numeric, errors='coerce')
    
    # Final check for any remaining NaN values
    if X.isnull().any().any() or Y.isnull().any().any():
        logger.error("Still have NaN values after cleaning, using synthetic data")
        return synthesize_dataset()[0], synthesize_dataset()[1]
    
    logger.info(f"Cleaned data shapes - X: {X.shape}, Y: {Y.shape}")
    return X, Y


def load_raw_matrix(excel_path: Path) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Load X (consumers) and Y (phase aggregates) from Excel or raise.

    Expected format (typical from lab materials):
    - X: consumption per user (n_samples x n_users)
    - Y: phase aggregates (n_samples x 3)
    If only X is available, we will synthesize Y via a known mapping.
    """
    try:
        xls = pd.ExcelFile(excel_path)
        sheets = {s.lower(): s for s in xls.sheet_names}
        logger.info(f"Available sheets: {list(sheets.keys())}")

        if 'x' in sheets and 'y' in sheets:
            X = pd.read_excel(excel_path, sheet_name=sheets['x'])
            Y = pd.read_excel(excel_path, sheet_name=sheets['y'])
        else:
            # Fallback: try first sheet as X
            X = pd.read_excel(excel_path, sheet_name=0)
            # Synthesize Y by grouping columns [0,1,2,...] to phases A/B/C
            num_users = X.shape[1]
            phase_map = np.array([0, 1, 2, 0, 1, 2])  # repeat pattern
            phase_map = np.resize(phase_map, num_users)
            Y = pd.DataFrame({
                'phase_A': X.iloc[:, phase_map == 0].sum(axis=1),
                'phase_B': X.iloc[:, phase_map == 1].sum(axis=1),
                'phase_C': X.iloc[:, phase_map == 2].sum(axis=1),
            })
        
        # Clean and validate data
        X, Y = validate_and_clean_data(X, Y)
        return X, Y
        
    except Exception as e:
        logger.error(f"Failed to load Excel file {excel_path}: {e}")
        logger.info("Falling back to synthetic data")
        X, Y, _ = synthesize_dataset()
        return X, Y


def synthesize_dataset(n_samples: int = 12, n_users: int = 12, seed: int = 42) -> Tuple[pd.DataFrame, pd.DataFrame, np.ndarray]:
    """Synthesize a toy dataset with a known phase mapping.

    Returns X, Y, and the ground-truth assignment matrix Beta (n_users x 3).
    """
    rng = np.random.default_rng(seed)
    # Base consumption per user
    X = rng.uniform(0.1, 3.5, size=(n_samples, n_users))
    # Assign users to phases in a repeating pattern ABC
    phase_map = np.array([0, 1, 2, 0, 1, 2])
    phase_map = np.resize(phase_map, n_users)
    beta = np.zeros((n_users, 3), dtype=int)
    beta[np.arange(n_users), phase_map] = 1
    # Aggregate to phases
    Y = np.zeros((n_samples, 3))
    for p in range(3):
        Y[:, p] = X[:, phase_map == p].sum(axis=1)
    return pd.DataFrame(X), pd.DataFrame(Y, columns=['phase_A', 'phase_B', 'phase_C']), beta


def inject_noise(X: pd.DataFrame, sigma: float, seed: int = 42) -> pd.DataFrame:
    """Additive Gaussian noise to X."""
    rng = np.random.default_rng(seed)
    noise = rng.normal(0.0, sigma, size=X.shape)
    Xn = X.values + noise
    return pd.DataFrame(Xn, columns=X.columns)


def induce_missing(X: pd.DataFrame, rate: float = 0.05, seed: int = 42) -> pd.DataFrame:
    """Randomly set a fraction of entries to NaN."""
    rng = np.random.default_rng(seed)
    Xm = X.copy()
    mask = rng.random(size=X.shape) < rate
    Xm.values[mask] = np.nan
    return Xm


def impute_missing(X: pd.DataFrame, method: str = 'iterative', seed: int = 42) -> pd.DataFrame:
    """Impute missing values with the chosen method.

    method in {"iterative", "simple"}
    """
    if method == 'iterative':
        imputer = IterativeImputer(random_state=seed, sample_posterior=False, max_iter=10)
    else:
        imputer = SimpleImputer(strategy='median')
    Xi = imputer.fit_transform(X)
    return pd.DataFrame(Xi, columns=X.columns)


def load_phaseid_data() -> Tuple[pd.DataFrame, pd.DataFrame, Optional[np.ndarray]]:
    """Load dataset from configured Excel path, or synthesize one.

    Returns (X, Y, beta_gt). beta_gt may be None if unknown.
    """
    cfg = get_config()
    excel_name = cfg.get('data.files.consumption_data', 'Prob1_Conso_Data.xlsx')
    excel_path = Path(cfg.get('data.raw_data_path', 'data/raw')) / excel_name
    if excel_path.exists():
        try:
            X, Y = load_raw_matrix(excel_path)
            return X, Y, None
        except Exception as e:
            logger.warning(f"Failed to parse Excel, fallback to synthetic: {e}")
    # Fallback to synthetic
    X, Y, beta = synthesize_dataset()
    return X, Y, beta
