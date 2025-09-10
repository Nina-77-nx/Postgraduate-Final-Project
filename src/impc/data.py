"""Synthetic data for impedance classification.

- Generate radial feeder with N buses
- Sample line impedances (R,X) and loads, compute approximate voltages/angles
- Extract features (dV, dTheta, branch currents, loss ratios, total load) and labels by impedance bins
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple, Dict
import numpy as np
import pandas as pd


@dataclass
class FeederConfig:
    n_buses: int = 6
    v_ref: float = 1.0
    n_samples: int = 1000
    r_range: Tuple[float, float] = (0.05, 0.3)
    x_range: Tuple[float, float] = (0.02, 0.2)
    load_range: Tuple[float, float] = (0.1, 2.0)
    power_factor: float = 0.95
    seed: int = 42


def sample_impedances(cfg: FeederConfig, rng: np.random.Generator) -> Tuple[np.ndarray, np.ndarray]:
    R = rng.uniform(cfg.r_range[0], cfg.r_range[1], size=cfg.n_buses - 1)
    X = rng.uniform(cfg.x_range[0], cfg.x_range[1], size=cfg.n_buses - 1)
    return R, X


def sample_loads(cfg: FeederConfig, rng: np.random.Generator) -> np.ndarray:
    P = rng.uniform(cfg.load_range[0], cfg.load_range[1], size=cfg.n_buses - 1)
    theta = np.arccos(cfg.power_factor)
    Q = P * np.tan(theta)
    S = P + 1j * Q
    return S


def approximate_flow(cfg: FeederConfig, R: np.ndarray, X: np.ndarray, S: np.ndarray) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Simple backward-forward like approximation on a chain feeder.

    Returns (V_mag, V_ang, branch_currents)
    """
    n = cfg.n_buses
    V = np.ones(n, dtype=complex) * cfg.v_ref
    I_load = np.conj(S / V[1:])  # initial current per load bus

    # Backward sweep: accumulate currents to the source
    I_branch = np.zeros(n - 1, dtype=complex)
    for i in range(n - 2, -1, -1):  # from last branch to first
        if i == n - 2:
            I_branch[i] = I_load[i]
        else:
            I_branch[i] = I_load[i] + I_branch[i + 1]

    # Forward sweep: voltage drops along branches
    Z = R + 1j * X
    for i in range(1, n):
        V[i] = V[i - 1] - Z[i - 1] * I_branch[i - 1]

    V_mag = np.abs(V)
    V_ang = np.angle(V)
    return V_mag, V_ang, I_branch


def extract_features_labels(cfg: FeederConfig) -> Tuple[pd.DataFrame, pd.Series]:
    rng = np.random.default_rng(cfg.seed)
    rows = []
    labels = []

    for _ in range(cfg.n_samples):
        R, X = sample_impedances(cfg, rng)
        S = sample_loads(cfg, rng)
        V_mag, V_ang, I_branch = approximate_flow(cfg, R, X, S)

        # Features
        dV = np.diff(V_mag)
        dTheta = np.diff(V_ang)
        I_abs = np.abs(I_branch)
        Pf = np.real(S)
        total_P = np.sum(Pf)
        loss = np.sum((I_abs ** 2) * R)
        loss_ratio = loss / (total_P + 1e-6)

        feat = {
            'total_P': total_P,
            'loss_ratio': loss_ratio,
            'mean_dV': np.mean(np.abs(dV)),
            'max_dV': np.max(np.abs(dV)),
            'mean_dTheta': np.mean(np.abs(dTheta)),
            'max_dTheta': np.max(np.abs(dTheta)),
            'mean_I': np.mean(I_abs),
            'max_I': np.max(I_abs),
            'sum_R': np.sum(R),
            'sum_X': np.sum(X),
            'mean_R': np.mean(R),
            'mean_X': np.mean(X)
        }
        rows.append(feat)

        # Label: bin by average R (3 classes)
        avg_R = np.mean(R)
        # equal-frequency bins via running quantiles approximation: use fixed thresholds as proxy
        # thresholds can be tuned; here use midpoints of range
        t1 = cfg.r_range[0] + (cfg.r_range[1] - cfg.r_range[0]) / 3
        t2 = cfg.r_range[0] + 2 * (cfg.r_range[1] - cfg.r_range[0]) / 3
        if avg_R < t1:
            y = 0
        elif avg_R < t2:
            y = 1
        else:
            y = 2
        labels.append(y)

    X = pd.DataFrame(rows)
    y = pd.Series(labels, name='label')
    return X, y
