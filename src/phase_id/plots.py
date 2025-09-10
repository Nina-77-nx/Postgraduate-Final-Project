"""Plots for phase identification experiments."""

from __future__ import annotations

from pathlib import Path
from typing import Optional

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from ..core.utils import ensure_path
from ..core.logger import get_logger

logger = get_logger(__name__)


def plot_error_vs_noise(csv_paths, save_path: Optional[str] = None, title: str = 'Error rate vs noise variance') -> None:
    """Plot error rate vs noise sigma for multiple CSV results."""
    plt.figure(figsize=(8, 5))
    for csv_path in csv_paths:
        df = pd.read_csv(csv_path)
        label = Path(csv_path).stem
        if 'error_rate' in df.columns:
            plt.plot(df['noise_sigma'], df['error_rate'], marker='o', label=label)
    plt.xlabel('Noise sigma')
    plt.ylabel('Error rate')
    plt.title(title)
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    if save_path:
        save_path = ensure_path(save_path)
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        logger.info(f"Saved plot: {save_path}")
    plt.close()


def plot_confusion(confmat_csv: str, save_path: Optional[str] = None, title: str = 'Confusion matrix') -> None:
    """Plot confusion matrix heatmap if stored as CSV or JSON-like list."""
    # Support reading a confusion matrix saved as CSV with 3x3 values
    df = pd.read_csv(confmat_csv, header=None)
    plt.figure(figsize=(4, 4))
    sns.heatmap(df.values, annot=True, fmt='g', cmap='Blues', cbar=False)
    plt.xlabel('Predicted')
    plt.ylabel('True')
    plt.title(title)
    plt.tight_layout()
    if save_path:
        save_path = ensure_path(save_path)
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        logger.info(f"Saved confusion matrix: {save_path}")
    plt.close()
