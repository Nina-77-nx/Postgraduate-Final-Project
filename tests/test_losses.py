"""Smoke tests for losses prediction pipelines."""

import pytest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from src.losses.baseline import run_losses_baseline
from src.losses.ours import run_losses_ours


def test_losses_baseline_smoke():
    out = run_losses_baseline()
    assert 'csv' in out


def test_losses_ours_smoke():
    out = run_losses_ours(model='pca_linear', n_components=4)
    assert 'csv' in out
