"""Data utilities for DC state estimation (toy)."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, Tuple

import numpy as np
import pandas as pd

from ..core.config import get_config
from ..core.logger import get_logger

logger = get_logger(__name__)


def load_network() -> Tuple[np.ndarray, int, pd.DataFrame]:
    """Load admittance Y, slack bus index (1-based in sheet), and load table."""
    cfg = get_config()
    excel_name = cfg.get('data.files.main_data', 'DASG_Prob2_new.xlsx')
    excel_path = Path(cfg.get('data.raw_data_path', 'data/raw')) / excel_name
    info = pd.read_excel(excel_path, sheet_name=cfg.get('data.sheets.info', 'Info'), header=None)
    slack = int(info.iloc[0, 1]) - 1
    net_info = pd.read_excel(excel_path, sheet_name=cfg.get('data.sheets.y_data', 'Y_Data'))
    load = pd.read_excel(excel_path, sheet_name=cfg.get('data.sheets.load_train', 'Load(t,Bus)'))
    load = load.iloc[:, 1:]

    # Build Y
    bmax = int(max(net_info.iloc[:, 0].max(), net_info.iloc[:, 1].max()))
    Y = np.zeros((bmax, bmax), dtype=complex)
    for _, row in net_info.iterrows():
        i = int(row.iloc[0]) - 1
        j = int(row.iloc[1]) - 1
        y = complex(str(row.iloc[2]).replace(',', '.').replace('i', 'j')) * cfg.get('network.network_factor', 100)
        Y[i, i] += y
        Y[j, j] += y
        Y[i, j] -= y
        Y[j, i] -= y
    return Y, slack, load


def dc_build_matrices(Y: np.ndarray, slack: int) -> Tuple[np.ndarray, np.ndarray]:
    """DC-SE design: H matrix for injection measurements z = B * theta, excluding slack.

    Use susceptance matrix B = imag(Y) and remove slack row/col.
    returns (B_red, map_idx): B reduced and index map from reduced to full.
    """
    B = np.imag(Y)
    keep = [k for k in range(Y.shape[0]) if k != slack]
    Bred = B[np.ix_(keep, keep)]
    return Bred, np.array(keep)


def synthesize_truth_and_measurements(Bred: np.ndarray, keep: np.ndarray, load_row: np.ndarray, noise_sigma: float = 0.02, seed: int = 42) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Synthesize DC angles (truth) and noisy injection measurements.

    - truth theta ~ small random angles (rad)
    - z = Bred * theta + e
    returns (theta_true, z_noisy, R, theta0)
    """
    rng = np.random.default_rng(seed)
    n = Bred.shape[0]
    theta_true = rng.normal(0.0, 0.02, size=n)  # small angles
    z = Bred @ theta_true
    e = rng.normal(0.0, noise_sigma, size=z.shape)
    z_noisy = z + e
    R = (noise_sigma ** 2) * np.eye(len(z))
    theta0 = np.zeros_like(theta_true)
    return theta_true, z_noisy, R, theta0
