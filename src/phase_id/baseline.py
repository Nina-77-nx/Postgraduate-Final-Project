"""Baseline OLS pipeline for phase identification.

- Fit multi-output linear regression from users to phase aggregates.
- Map users to phases by argmax of coefficients.
- Evaluate accuracy and confusion matrix.
"""

from __future__ import annotations

from typing import Dict, Tuple, Optional
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import confusion_matrix

from .data import load_phaseid_data, inject_noise, induce_missing, impute_missing
from ..core.config import get_config
from ..core.logger import get_logger
from ..core.utils import ensure_path

logger = get_logger(__name__)


def fit_ols(X: pd.DataFrame, Y: pd.DataFrame) -> np.ndarray:
    """Fit OLS and return coefficient matrix (n_users x 3)."""
    model = LinearRegression(fit_intercept=False)
    model.fit(X.values, Y.values)
    # Coeff shape: (n_users, n_outputs)
    B = model.coef_.T  # shape (n_users x 3)
    return B


def map_phases(B: np.ndarray) -> np.ndarray:
    """Map each user to a phase by argmax over 3 columns.

    Returns beta_hat: (n_users x 3) one-hot.
    """
    n_users = B.shape[0]
    phases = np.argmax(B, axis=1)
    beta = np.zeros((n_users, 3), dtype=int)
    beta[np.arange(n_users), phases] = 1
    return beta


def error_rate(beta_hat: np.ndarray, beta_gt: np.ndarray) -> float:
    """Compute assignment error rate."""
    return float(np.mean(np.any(beta_hat != beta_gt, axis=1)))


def evaluate(beta_hat: np.ndarray, beta_gt: Optional[np.ndarray]) -> Dict:
    """Return metrics and confusion matrix if ground truth is available."""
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


def run_phaseid_baseline(noise_grid=(0.0, 0.1, 0.2, 0.3), missing_rate=0.0, imputer: Optional[str] = None) -> Dict:
    """Run OLS baseline over a noise grid; save metrics to CSV.

    Returns a dict containing per-noise metrics.
    """
    cfg = get_config()
    X, Y, beta_gt = load_phaseid_data()

    # Optionally induce missing and impute
    if missing_rate > 0.0:
        X = induce_missing(X, rate=missing_rate)
        if imputer is not None:
            X = impute_missing(X, method=imputer)

    results = []
    for sigma in noise_grid:
        Xn = inject_noise(X, sigma=sigma)
        B = fit_ols(Xn, Y)
        beta_hat = map_phases(B)
        metrics = evaluate(beta_hat, beta_gt)
        metrics.update({'noise_sigma': sigma})
        results.append(metrics)

    results_df = pd.DataFrame(results)
    out_dir = ensure_path(cfg.get_output_path('results') / 'phase_id')
    out_csv = out_dir / 'metrics_baseline.csv'
    results_df.to_csv(out_csv, index=False)
    logger.info(f"Baseline metrics saved: {out_csv}")
    return {'results': results, 'csv': str(out_csv)}
