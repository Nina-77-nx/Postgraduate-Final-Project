"""Robust state estimation using Huber IRLS (DC model)."""

from __future__ import annotations

from pathlib import Path
from typing import Dict

import numpy as np
import pandas as pd

from .data import load_network, dc_build_matrices, synthesize_truth_and_measurements
from ..core.config import get_config
from ..core.logger import get_logger
from ..core.utils import ensure_path

logger = get_logger(__name__)


def huber_weights(r: np.ndarray, delta: float) -> np.ndarray:
    """Huber weights for residual vector r."""
    a = np.abs(r)
    w = np.where(a <= delta, 1.0, delta / a)
    return w


def wls(H: np.ndarray, z: np.ndarray, W: np.ndarray) -> np.ndarray:
    A = H.T @ W @ H
    b = H.T @ W @ z
    try:
        x = np.linalg.solve(A, b)
    except np.linalg.LinAlgError:
        x = np.linalg.pinv(A) @ b
    return x


def run_se_robust(delta: float = 1.5, max_iter: int = 20, tol: float = 1e-6) -> Dict:
    cfg = get_config()
    Y, slack, load = load_network()
    Bred, keep = dc_build_matrices(Y, slack)
    t = 0
    theta_true, z, R, theta0 = synthesize_truth_and_measurements(Bred, keep, load.iloc[t].values)

    # initial WLS with identity weights
    x = np.zeros(Bred.shape[0])
    W = np.eye(len(z))

    for _ in range(max_iter):
        x_new = wls(Bred, z, W)
        r = z - Bred @ x_new
        w_vec = huber_weights(r, delta)
        W_new = np.diag(w_vec)
        if np.linalg.norm(x_new - x) < tol:
            x = x_new
            break
        x, W = x_new, W_new

    mse = float(np.mean((x - theta_true) ** 2))

    figs_dir = ensure_path(Path(cfg.get('output.figures_path', 'reports/figures')) / 'state_est')
    out_dir = ensure_path(Path(cfg.get('output.results_path', 'experiments/results')) / 'state_est')

    # save a simple scatter plot
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(5, 4))
    ax.scatter(theta_true, x, alpha=0.7)
    lims = [min(ax.get_xlim()[0], ax.get_ylim()[0]), max(ax.get_xlim()[1], ax.get_ylim()[1])]
    ax.plot(lims, lims, 'r--')
    ax.set_xlabel('True angle (rad)')
    ax.set_ylabel('Estimated angle (rad)')
    ax.set_title('Robust SE (Huber)')
    fig.tight_layout()
    fig.savefig(figs_dir / 'robust_est_vs_truth.png', dpi=300)
    plt.close(fig)

    out_csv = out_dir / 'metrics_se_robust.csv'
    pd.DataFrame([{'mse_theta': mse, 'method': 'huber', 'delta': delta}]).to_csv(out_csv, index=False)
    logger.info(f"SE robust saved: {out_csv}")
    return {'mse': mse, 'csv': str(out_csv)}
