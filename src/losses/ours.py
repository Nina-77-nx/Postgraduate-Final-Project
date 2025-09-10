"""Advanced losses prediction: PCA/SVD compression + linear/tree models.

- PCA (or TruncatedSVD) + LinearRegression
- RandomForestRegressor on raw features
- Save comparison metrics and residual plots
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, Tuple

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.decomposition import PCA, TruncatedSVD
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline

from .data import load_losses_dataset
from ..core.config import get_config
from ..core.logger import get_logger
from ..core.utils import ensure_path, calculate_metrics

logger = get_logger(__name__)


def _plot_residuals(y_true: np.ndarray, y_pred: np.ndarray, out_dir: Path, prefix: str) -> None:
    out_dir = ensure_path(out_dir)
    resid = y_true - y_pred
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.scatter(y_pred, resid, alpha=0.6)
    ax.axhline(0.0, color='r', linestyle='--', linewidth=1)
    ax.set_xlabel('Fitted')
    ax.set_ylabel('Residuals')
    ax.set_title('Residuals vs Fitted')
    fig.tight_layout()
    fig.savefig(out_dir / f'{prefix}_resid_fitted.png', dpi=300)
    plt.close(fig)


def run_losses_ours(n_components: int = 8, model: str = 'pca_linear', rf_trees: int = 200, rf_depth: int = 6) -> Dict:
    """Run advanced pipeline and save metrics and plots.

    model in {"pca_linear", "svd_linear", "rf"}
    """
    cfg = get_config()
    X_train, y_train, X_test, y_test = load_losses_dataset()

    figs_dir = Path(cfg.get('output.figures_path', 'reports/figures')) / 'losses'
    out_dir = Path(cfg.get('output.results_path', 'experiments/results')) / 'losses'
    ensure_path(figs_dir)
    ensure_path(out_dir)

    if model == 'pca_linear':
        pipe = Pipeline([
            ('scaler', StandardScaler()),
            ('pca', PCA(n_components=n_components, random_state=42)),
            ('lr', LinearRegression())
        ])
    elif model == 'svd_linear':
        pipe = Pipeline([
            ('scaler', StandardScaler(with_mean=False)),
            ('svd', TruncatedSVD(n_components=n_components, random_state=42)),
            ('lr', LinearRegression())
        ])
    elif model == 'rf':
        pipe = Pipeline([
            ('scaler', StandardScaler()),
            ('rf', RandomForestRegressor(n_estimators=rf_trees, max_depth=rf_depth, random_state=42, n_jobs=-1))
        ])
    else:
        raise ValueError(f'Unknown model: {model}')

    pipe.fit(X_train.values, y_train.values)
    y_pred = pipe.predict(X_test.values)
    metrics = calculate_metrics(y_test.values, y_pred)

    # Save metrics
    out_csv = out_dir / f'metrics_losses_ours_{model}.csv'
    pd.DataFrame([metrics]).to_csv(out_csv, index=False)

    # Save diagnostics
    _plot_residuals(y_test.values, y_pred, figs_dir, f'ours_{model}')

    logger.info(f"Ours losses metrics saved: {out_csv}")
    return {'metrics': metrics, 'csv': str(out_csv)}
