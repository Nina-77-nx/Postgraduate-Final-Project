"""Smoke test for Markov chain module."""

import pytest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from src.markov.model import run_markov


def test_markov_smoke():
    out = run_markov(method='kmeans', num_states=3, smooth_win=1)
    assert 'P_path' in out and 'metrics_path' in out
