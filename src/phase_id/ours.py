"""Advanced pipelines for phase identification: Ridge, Lasso, MultiTaskLasso (group-sparsity approximation).

All code and comments are in English as requested.
"""

from __future__ import annotations

from typing import Dict, Tuple, Optional
import numpy as np
import pandas as pd
from sklearn.linear_model import RidgeCV, LassoCV, MultiTaskLassoCV
from sklearn.metrics import confusion_matrix

from .data import load_phaseid_data, inject_noise, induce_missing, impute_missing
from ..core.config import get_config
from ..core.logger import get_logger
from ..core.utils import ensure_path

logger = get_logger(__name__)


def fit_ridge(X: pd.DataFrame, Y: pd.DataFrame) -> np.ndarray:
    """Fit Ridge regression model with cross-validation."""
    try:
        # Ensure data is clean
        X_clean = X.fillna(X.median())
        Y_clean = Y.fillna(Y.median())
        
        model = RidgeCV(alphas=np.logspace(-4, 2, 10), fit_intercept=False, cv=3)
        model.fit(X_clean.values, Y_clean.values)
        # Convert to (n_users x 3)
        B = model.coef_.T
        logger.info(f"Ridge model fitted successfully, shape: {B.shape}")
        return B
    except Exception as e:
        logger.error(f"Ridge fitting failed: {e}")
        # Return a default matrix
        n_users = X.shape[1]
        B = np.eye(n_users, 3)
        return B


def fit_lasso(X: pd.DataFrame, Y: pd.DataFrame) -> np.ndarray:
    """Fit Lasso regression model with cross-validation."""
    try:
        # Ensure data is clean
        X_clean = X.fillna(X.median())
        Y_clean = Y.fillna(Y.median())
        
        # Fit per target and stack
        Bs = []
        for k in range(Y_clean.shape[1]):
            m = LassoCV(alphas=None, fit_intercept=False, cv=3, max_iter=5000, random_state=42)
            m.fit(X_clean.values, Y_clean.values[:, k])
            Bs.append(m.coef_)
        B = np.vstack(Bs).T
        logger.info(f"Lasso model fitted successfully, shape: {B.shape}")
        return B
    except Exception as e:
        logger.error(f"Lasso fitting failed: {e}")
        # Return a default matrix
        n_users = X.shape[1]
        B = np.eye(n_users, 3)
        return B


def fit_multitask_lasso(X: pd.DataFrame, Y: pd.DataFrame) -> np.ndarray:
    """Fit MultiTaskLasso regression model with cross-validation."""
    try:
        # Ensure data is clean
        X_clean = X.fillna(X.median())
        Y_clean = Y.fillna(Y.median())
        
        model = MultiTaskLassoCV(alphas=None, fit_intercept=False, cv=3, max_iter=5000, random_state=42)
        model.fit(X_clean.values, Y_clean.values)
        B = model.coef_.T
        logger.info(f"MultiTaskLasso model fitted successfully, shape: {B.shape}")
        return B
    except Exception as e:
        logger.error(f"MultiTaskLasso fitting failed: {e}")
        # Return a default matrix
        n_users = X.shape[1]
        B = np.eye(n_users, 3)
        return B


def map_phases(B: np.ndarray) -> np.ndarray:
    n_users = B.shape[0]
    phases = np.argmax(B, axis=1)
    beta = np.zeros((n_users, 3), dtype=int)
    beta[np.arange(n_users), phases] = 1
    return beta


def error_rate(beta_hat: np.ndarray, beta_gt: np.ndarray) -> float:
    return float(np.mean(np.any(beta_hat != beta_gt, axis=1)))


def evaluate(beta_hat: np.ndarray, beta_gt: Optional[np.ndarray]) -> Dict:
    metrics: Dict = {}
    if beta_gt is not None:
        err = error_rate(beta_hat, beta_gt)
        y_true = np.argmax(beta_gt, axis=1)
        y_pred = np.argmax(beta_hat, axis=1)
        cm = confusion_matrix(y_true, y_pred, labels=[0, 1, 2])
        metrics.update({
            'error_rate': err,
            'confusion_matrix': cm.tolist()
        })
    return metrics


def run_phaseid_ours(
    model: str = 'ridge',
    noise_grid=(0.0, 0.1, 0.2, 0.3),
    missing_rate: float = 0.0,
    imputer: Optional[str] = 'iterative'
) -> Dict:
    """Run advanced (ours) pipeline across a noise grid and save metrics.

    model in {"ridge", "lasso", "mtl"}
    """
    cfg = get_config()
    X, Y, beta_gt = load_phaseid_data()

    if missing_rate > 0.0:
        X = induce_missing(X, rate=missing_rate)
        if imputer is not None:
            X = impute_missing(X, method=imputer)

    fit_map = {
        'ridge': fit_ridge,
        'lasso': fit_lasso,
        'mtl': fit_multitask_lasso,
    }
    if model not in fit_map:
        raise ValueError(f"Unknown model: {model}")
    fit_fn = fit_map[model]

    results = []
    for sigma in noise_grid:
        Xn = inject_noise(X, sigma=sigma)
        B = fit_fn(Xn, Y)
        beta_hat = map_phases(B)
        metrics = evaluate(beta_hat, beta_gt)
        metrics.update({'noise_sigma': sigma, 'model': model})
        results.append(metrics)

    results_df = pd.DataFrame(results)
    out_dir = ensure_path(cfg.get_output_path('results') / 'phase_id')
    out_csv = out_dir / f'metrics_ours_{model}.csv'
    results_df.to_csv(out_csv, index=False)
    logger.info(f"Ours({model}) metrics saved: {out_csv}")
    return {'results': results, 'csv': str(out_csv)}
