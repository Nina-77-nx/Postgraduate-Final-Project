"""Smoke test for impedance classification."""

import pytest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from src.impc.model import train_and_eval


def test_impc_smoke():
    out = train_and_eval(models=['lr'], n_samples=200, seed=42)
    assert 'csv' in out
