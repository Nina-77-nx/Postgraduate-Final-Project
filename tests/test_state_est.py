"""Smoke tests for state estimation (DC) pipelines."""

import pytest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from src.state_estimation.baseline import run_se_baseline
from src.state_estimation.robust import run_se_robust


def test_se_baseline_smoke():
    out = run_se_baseline(pseudo='none')
    assert 'csv' in out and out['mse'] >= 0


def test_se_robust_smoke():
    out = run_se_robust()
    assert 'csv' in out and out['mse'] >= 0
