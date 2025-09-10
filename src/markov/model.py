"""Markov chain state assignment and transition estimation."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, Tuple, Optional

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.cluster import KMeans

from .data import load_total_load_series, smooth_series
from ..core.config import get_config
from ..core.logger import get_logger
from ..core.utils import ensure_path, save_json

logger = get_logger(__name__)


def assign_states(series: pd.Series, method: str = 'kmeans', num_states: int = 3, bins: Optional[str] = None, seed: int = 42) -> np.ndarray:
    """Assign discrete states to a continuous series.

    method in {"kmeans", "bin"}; if bin, use qcut (quantile) when bins='quantile', else equal-width.
    Returns integer labels in [0, num_states-1] with ordering low->high.
    """
    x = series.values.reshape(-1, 1)
    if method == 'kmeans':
        km = KMeans(n_clusters=num_states, n_init=10, random_state=seed)
        labels = km.fit_predict(x)
        # order by cluster center
        centers = km.cluster_centers_.flatten()
        order = np.argsort(centers)  # low->high
        # map to 0..K-1 by center order
        mapping = {old: new for new, old in enumerate(order)}
        labels = np.vectorize(mapping.get)(labels)
        return labels
    else:
        if bins == 'quantile':
            cats = pd.qcut(series, q=num_states, labels=False, duplicates='drop')
        else:
            cats = pd.cut(series, bins=num_states, labels=False, include_lowest=True)
        return cats.astype(int).values


def estimate_transition(labels: np.ndarray, num_states: int) -> np.ndarray:
    """Estimate row-stochastic transition matrix with Laplace smoothing."""
    T = np.zeros((num_states, num_states), dtype=float)
    for i in range(len(labels) - 1):
        a, b = labels[i], labels[i + 1]
        if 0 <= a < num_states and 0 <= b < num_states:
            T[a, b] += 1.0
    # Laplace smoothing
    eps = 1e-6
    T += eps
    T = T / T.sum(axis=1, keepdims=True)
    return T


def steady_state(P: np.ndarray) -> np.ndarray:
    """Compute steady-state distribution via eigen decomposition of P^T."""
    w, v = np.linalg.eig(P.T)
    idx = np.argmin(np.abs(w - 1.0))
    stat = np.real(v[:, idx])
    stat = np.where(stat < 0, 0, stat)
    stat = stat / stat.sum()
    return stat


def evaluate_mc(labels: np.ndarray, P: np.ndarray) -> Dict:
    """Compare steady-state distribution with empirical state frequencies."""
    num_states = P.shape[0]
    emp = np.bincount(labels, minlength=num_states).astype(float)
    emp = emp / emp.sum()
    pi = steady_state(P)
    l1 = float(np.sum(np.abs(emp - pi)))
    # avoid zeros for KL
    emp_s = np.where(emp == 0, 1e-8, emp)
    pi_s = np.where(pi == 0, 1e-8, pi)
    kl = float(np.sum(emp_s * np.log(emp_s / pi_s)))
    corr = float(np.corrcoef(emp, pi)[0, 1]) if np.std(emp) > 0 and np.std(pi) > 0 else 0.0
    return {'l1': l1, 'kl': kl, 'corr': corr, 'empirical': emp.tolist(), 'steady': pi.tolist()}


def plot_transition_heatmap(P: np.ndarray, out_path: Path) -> None:
    out_path = ensure_path(out_path)
    fig, ax = plt.subplots(figsize=(5, 4))
    sns.heatmap(P, annot=True, fmt='.2f', cmap='Blues', cbar=False, ax=ax)
    ax.set_xlabel('Next state')
    ax.set_ylabel('Current state')
    ax.set_title('Transition matrix')
    fig.tight_layout()
    fig.savefig(out_path, dpi=300)
    plt.close(fig)


def plot_steady_vs_empirical(metrics: Dict, out_path: Path) -> None:
    out_path = ensure_path(out_path)
    emp = np.array(metrics['empirical'])
    pi = np.array(metrics['steady'])
    idx = np.arange(len(emp))
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.bar(idx - 0.2, emp, width=0.4, label='Empirical')
    ax.bar(idx + 0.2, pi, width=0.4, label='Steady')
    ax.set_xlabel('State')
    ax.set_ylabel('Probability')
    ax.set_title('Empirical vs Steady-state distribution')
    ax.legend()
    fig.tight_layout()
    fig.savefig(out_path, dpi=300)
    plt.close(fig)


def run_markov(method: str = 'kmeans', num_states: int = 3, bins: Optional[str] = None, smooth_win: int = 1) -> Dict:
    cfg = get_config()
    s = load_total_load_series()
    s = smooth_series(s, window=smooth_win)

    labels = assign_states(s, method=method, num_states=num_states, bins=bins, seed=42)
    P = estimate_transition(labels, num_states)
    metrics = evaluate_mc(labels, P)

    # Save artifacts
    results_dir = ensure_path(Path(cfg.get('output.results_path', 'experiments/results')) / 'markov')
    figures_dir = ensure_path(Path(cfg.get('output.figures_path', 'reports/figures')) / 'markov')

    pd.DataFrame(P).to_csv(results_dir / 'transition_matrix.csv', index=False, header=False)
    pd.DataFrame(labels, columns=['state']).to_csv(results_dir / 'state_sequence.csv', index=False)
    save_json({'metrics': metrics, 'method': method, 'num_states': num_states}, results_dir / 'metrics_mc.json')

    plot_transition_heatmap(P, figures_dir / 'transition_heatmap.png')
    plot_steady_vs_empirical(metrics, figures_dir / 'steady_vs_empirical.png')

    logger.info('Markov chain run completed.')
    return {'P_path': str(results_dir / 'transition_matrix.csv'), 'metrics_path': str(results_dir / 'metrics_mc.json')}
