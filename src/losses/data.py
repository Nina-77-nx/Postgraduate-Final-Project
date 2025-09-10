"""Data utilities for losses prediction.

- Load network from Excel: Y_Data, Load(t,Bus), Test_Load(t,Bus)
- Build admittance matrix Y, derive simple per-time losses using ohmic approximation
- Construct (X, y) for regression
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, Tuple

import numpy as np
import pandas as pd

from ..core.config import get_config
from ..core.logger import get_logger

logger = get_logger(__name__)


def load_excel() -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Load Excel sheets with improved error handling.

    Returns (net_info, load_train, load_test)
    """
    cfg = get_config()
    excel_name = cfg.get('data.files.main_data', 'DASG_Prob2_new.xlsx')
    excel_path = Path(cfg.get('data.raw_data_path', 'data/raw')) / excel_name
    sheets = cfg.get('data.sheets', {})
    
    logger.info(f"Loading Excel file: {excel_path}")
    
    try:
        # Check if file exists
        if not excel_path.exists():
            raise FileNotFoundError(f"Excel file not found: {excel_path}")
        
        # Read Excel file
        xls = pd.ExcelFile(excel_path)
        logger.info(f"Available sheets: {xls.sheet_names}")
        
        # Load network info
        y_data_sheet = sheets.get('y_data', 'Y_Data')
        if y_data_sheet in xls.sheet_names:
            net_info = pd.read_excel(excel_path, sheet_name=y_data_sheet)
            logger.info(f"Loaded network info: {net_info.shape}")
        else:
            logger.warning(f"Sheet '{y_data_sheet}' not found, using first sheet")
            net_info = pd.read_excel(excel_path, sheet_name=0)
        
        # Load training load data
        load_train_sheet = sheets.get('load_train', 'Load(t,Bus)')
        if load_train_sheet in xls.sheet_names:
            load_train = pd.read_excel(excel_path, sheet_name=load_train_sheet)
            logger.info(f"Loaded training load data: {load_train.shape}")
        else:
            logger.warning(f"Sheet '{load_train_sheet}' not found, using second sheet")
            load_train = pd.read_excel(excel_path, sheet_name=1)
        
        # Load test load data
        load_test_sheet = sheets.get('load_test', 'Test_Load(t,Bus)')
        if load_test_sheet in xls.sheet_names:
            load_test = pd.read_excel(excel_path, sheet_name=load_test_sheet)
            logger.info(f"Loaded test load data: {load_test.shape}")
        else:
            logger.warning(f"Sheet '{load_test_sheet}' not found, using third sheet")
            load_test = pd.read_excel(excel_path, sheet_name=2)

        # Clean data - drop first column if it is time index embedded
        if load_train.shape[1] > 0 and not np.issubdtype(load_train.dtypes[0], np.number):
            load_train = load_train.iloc[:, 1:]
            logger.info("Dropped non-numeric first column from training data")
        
        if load_test.shape[1] > 0:
            if not np.issubdtype(load_test.dtypes[0], np.number):
                load_test = load_test.iloc[:, 1:]
                logger.info("Dropped non-numeric first column from test data")
        
        # Validate data
        if net_info.empty or load_train.empty:
            raise ValueError("Empty data loaded from Excel")
        
        logger.info(f"Final data shapes - net_info: {net_info.shape}, load_train: {load_train.shape}, load_test: {load_test.shape}")
        return net_info, load_train, load_test
        
    except Exception as e:
        logger.error(f"Failed to load Excel data: {e}")
        logger.info("Generating synthetic data for losses prediction")
        # Generate synthetic data as fallback
        return generate_synthetic_losses_data()


def generate_synthetic_losses_data() -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Generate synthetic data for losses prediction when Excel loading fails."""
    logger.info("Generating synthetic losses data")
    
    # Generate network info (bus connections)
    net_info = pd.DataFrame({
        'bus_i': [1, 1, 2, 2, 3],
        'bus_j': [2, 3, 3, 4, 4],
        'y_str': ['0.02-0.2i', '0.01-0.1i', '0.015-0.15i', '0.025-0.25i', '0.03-0.3i']
    })
    
    # Generate load data
    n_samples = 24
    n_buses = 4
    
    # Training load data
    load_train = pd.DataFrame()
    for i in range(n_buses):
        load_train[f'bus_{i+1}'] = np.random.uniform(0.5, 2.0, n_samples)
    
    # Test load data
    load_test = pd.DataFrame()
    for i in range(n_buses):
        load_test[f'bus_{i+1}'] = np.random.uniform(0.5, 2.0, n_samples//2)
    
    logger.info(f"Generated synthetic data - net_info: {net_info.shape}, load_train: {load_train.shape}, load_test: {load_test.shape}")
    return net_info, load_train, load_test


def build_admittance(net_info: pd.DataFrame, network_factor: float = 100.0) -> np.ndarray:
    """Build bus admittance matrix Y from Y_Data sheet (string like '0,02-0,2i')."""
    # Columns: bus_i, bus_j, y_str
    bmax = int(max(net_info.iloc[:, 0].max(), net_info.iloc[:, 1].max()))
    Y = np.zeros((bmax, bmax), dtype=complex)
    for _, row in net_info.iterrows():
        i = int(row.iloc[0]) - 1
        j = int(row.iloc[1]) - 1
        y_str = str(row.iloc[2]).replace(',', '.').replace('i', 'j')
        y = complex(y_str) * network_factor
        Y[i, i] += y
        Y[j, j] += y
        Y[i, j] -= y
        Y[j, i] -= y
    return Y


def compute_losses_per_time(Y: np.ndarray, P: np.ndarray, cos_phi: float = 0.95) -> np.ndarray:
    """Compute simple network active power losses for each time point using a DC-like approximation.

    - Convert active power vector per bus to complex injection assuming constant cos_phi
    - Solve reduced system excluding slack bus: V = Y^-1 * I (very simplified)
    - Approximate branch currents from bus voltage differences along non-zero off-diagonals
    - Sum I^2 * R per branch, where R = Re(1/y_ij)
    Note: This is a simplified proxy to build a regression target, not a full AC power flow.
    """
    n_bus = Y.shape[0]
    # choose slack as last bus for simplicity
    slack = n_bus - 1
    # Reduced Y (remove slack)
    keep = [k for k in range(n_bus) if k != slack]
    Yl = Y[np.ix_(keep, keep)]

    theta = np.arccos(cos_phi)
    I_losses = []
    for t in range(P.shape[0]):
        # active power per non-slack bus (negative for load)
        p = -P[t, keep]
        S = p * np.exp(1j * theta)
        # assume V ~ 1∠0 p.u., then I ≈ conj(S/V) ≈ conj(S)
        Iinj = np.conj(S)
        # solve V (linearized): V = Yl^-1 * Iinj
        try:
            Vl = np.linalg.solve(Yl, Iinj)
        except np.linalg.LinAlgError:
            Vl = np.linalg.pinv(Yl) @ Iinj
        # reconstruct full V with slack = 1+0j
        V = np.ones(n_bus, dtype=complex)
        V[keep] = Vl
        
        # branch currents and losses
        losses_t = 0.0
        for i in range(n_bus):
            for j in range(i + 1, n_bus):
                yij = Y[i, j]
                if abs(yij) != 0:
                    Zij = 1 / yij if yij != 0 else 0
                    Rij = np.real(Zij)
                    Iij = (V[i] - V[j]) * yij
                    losses_t += (abs(Iij) ** 2) * Rij
        I_losses.append(np.real(losses_t))
    return np.array(I_losses)


def build_features(load: pd.DataFrame, Y: np.ndarray) -> pd.DataFrame:
    """Construct simple features from load and network descriptors."""
    # Basic features: per-bus load, total load, quadratic terms
    X = load.copy()
    X.columns = [f"P_bus{c+1}" for c in range(X.shape[1])]
    X['P_total'] = X.sum(axis=1)
    for c in range(X.shape[1] - 1):
        X[f"P_bus{c+1}_sq"] = X.iloc[:, c] ** 2
    # Network scalar features
    X['Y_diag_sum'] = np.real(np.diag(Y)).sum()
    X['Y_offdiag_abs_sum'] = np.sum(np.abs(Y) - np.diag(np.abs(Y)))
    return X


def load_losses_dataset() -> Tuple[pd.DataFrame, pd.Series, pd.DataFrame, pd.Series]:
    """Load dataset and return (X_train, y_train, X_test, y_test)."""
    cfg = get_config()
    net_info, load_train, load_test = load_excel()
    Y = build_admittance(net_info, network_factor=cfg.get('network.network_factor', 100.0))

    # compute targets: per-time losses
    y_train = compute_losses_per_time(Y, load_train.values, cos_phi=cfg.get('network.cos_phi', 0.95))
    y_test = compute_losses_per_time(Y, load_test.values, cos_phi=cfg.get('network.cos_phi', 0.95))

    # features
    X_train = build_features(load_train, Y)
    X_test = build_features(load_test, Y)

    return X_train, pd.Series(y_train, name='losses'), X_test, pd.Series(y_test, name='losses')
