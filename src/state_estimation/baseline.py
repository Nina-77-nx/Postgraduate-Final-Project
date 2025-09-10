"""WLS baseline for DC state estimation with pseudo-measurements.

- Build DC model z = H x + e (H=Bred)
- WLS solution, with optional pseudo-measurements (hard/soft)
- Save estimate vs truth scatter and residual histogram
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, Literal, Optional

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from .data import load_network, dc_build_matrices, synthesize_truth_and_measurements
from ..core.config import get_config
from ..core.logger import get_logger
from ..core.utils import ensure_path, calculate_metrics

logger = get_logger(__name__)


PseudoMode = Literal['none', 'hard', 'soft']


def wls(H: np.ndarray, z: np.ndarray, R: np.ndarray) -> np.ndarray:
    W = np.linalg.inv(R)
    A = H.T @ W @ H
    b = H.T @ W @ z
    try:
        x = np.linalg.solve(A, b)
    except np.linalg.LinAlgError:
        x = np.linalg.pinv(A) @ b
    return x


def add_pseudo(H: np.ndarray, z: np.ndarray, R: np.ndarray, mode: PseudoMode = 'none', weight: float = 1e6) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    if mode == 'none':
        return H, z, R
    n = H.shape[1]
    if mode == 'hard':
        # Enforce theta[0]=0 as an example equality (can be any known angle)
        # Hard constraint via big-weight pseudo is equivalent to KKT when weight->inf
        Hp = np.zeros((1, n))
        Hp[0, 0] = 1.0
        zp = np.array([0.0])
        Rp = np.eye(1) / weight
        H2 = np.vstack([H, Hp])
        z2 = np.concatenate([z, zp])
        R2 = np.block([[R, np.zeros((R.shape[0], 1))], [np.zeros((1, R.shape[1])), Rp]])
        return H2, z2, R2
    else:  # soft
        Hp = np.zeros((1, n))
        Hp[0, 0] = 1.0
        zp = np.array([0.0])
        Rp = np.eye(1) / weight
        H2 = np.vstack([H, Hp])
        z2 = np.concatenate([z, zp])
        R2 = np.block([[R, np.zeros((R.shape[0], 1))], [np.zeros((1, R.shape[1])), Rp]])
        return H2, z2, R2


def _plots(theta_true: np.ndarray, theta_hat: np.ndarray, residuals: np.ndarray, out_dir: Path, prefix: str) -> None:
    out_dir = ensure_path(out_dir)
    # scatter truth vs estimate
    fig, ax = plt.subplots(figsize=(5, 4))
    ax.scatter(theta_true, theta_hat, alpha=0.7)
    lims = [min(ax.get_xlim()[0], ax.get_ylim()[0]), max(ax.get_xlim()[1], ax.get_ylim()[1])]
    ax.plot(lims, lims, 'r--')
    ax.set_xlabel('True angle (rad)')
    ax.set_ylabel('Estimated angle (rad)')
    ax.set_title('Estimate vs Truth')
    fig.tight_layout()
    fig.savefig(out_dir / f'{prefix}_est_vs_truth.png', dpi=300)
    plt.close(fig)

    # residual histogram
    fig, ax = plt.subplots(figsize=(5, 4))
    ax.hist(residuals, bins=20, edgecolor='black', alpha=0.7)
    ax.set_title('Residuals histogram')
    fig.tight_layout()
    fig.savefig(out_dir / f'{prefix}_resid_hist.png', dpi=300)
    plt.close(fig)


def run_se_baseline(pseudo: PseudoMode = 'none') -> Dict:
    cfg = get_config()
    Y, slack, load = load_network()
    Bred, keep = dc_build_matrices(Y, slack)
    # pick one time index
    t = 0
    theta_true, z_noisy, R, theta0 = synthesize_truth_and_measurements(Bred, keep, load.iloc[t].values)

    H = Bred
    H2, z2, R2 = add_pseudo(H, z_noisy, R, mode=pseudo)
    theta_hat = wls(H2, z2, R2)

    # metrics use MSE between theta_hat and theta_true
    mse = float(np.mean((theta_hat - theta_true) ** 2))

    figs_dir = Path(cfg.get('output.figures_path', 'reports/figures')) / 'state_est'
    out_dir = Path(cfg.get('output.results_path', 'experiments/results')) / 'state_est'
    ensure_path(figs_dir)
    ensure_path(out_dir)
    _plots(theta_true, theta_hat, z2 - H2 @ theta_hat, figs_dir, f'baseline_{pseudo}')

    out_csv = out_dir / f'metrics_se_baseline_{pseudo}.csv'
    pd.DataFrame([{'mse_theta': mse, 'pseudo': pseudo}]).to_csv(out_csv, index=False)
    logger.info(f"SE baseline saved: {out_csv}")
    return {'mse': mse, 'csv': str(out_csv)}
