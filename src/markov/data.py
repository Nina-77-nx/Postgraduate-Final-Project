"""Data utilities for Markov chain on load series."""

from __future__ import annotations

from pathlib import Path
from typing import Tuple

import numpy as np
import pandas as pd

from ..core.config import get_config
from ..core.logger import get_logger

logger = get_logger(__name__)


def load_total_load_series() -> pd.Series:
    """Load total load time series from Excel (Load(t,Bus))."""
    cfg = get_config()
    excel_name = cfg.get('data.files.main_data', 'DASG_Prob2_new.xlsx')
    excel_path = Path(cfg.get('data.raw_data_path', 'data/raw')) / excel_name
    sheet = cfg.get('data.sheets.load_train', 'Load(t,Bus)')
    df = pd.read_excel(excel_path, sheet_name=sheet)
    # drop first column (time) and sum across buses
    df = df.iloc[:, 1:]
    total = df.sum(axis=1)
    total.name = 'total_load'
    return total


def smooth_series(s: pd.Series, window: int = 3) -> pd.Series:
    if window and window > 1:
        return s.rolling(window, min_periods=1, center=False).mean()
    return s
