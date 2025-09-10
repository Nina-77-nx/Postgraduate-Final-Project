"""Smoke tests for phase identification pipelines."""

import pytest
from pathlib import Path
import sys

# add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from src.phase_id.baseline import run_phaseid_baseline
from src.phase_id.ours import run_phaseid_ours


def test_phaseid_baseline_smoke():
    out = run_phaseid_baseline(noise_grid=(0.0, 0.1))
    assert 'csv' in out


def test_phaseid_ours_smoke():
    out = run_phaseid_ours(model='ridge', noise_grid=(0.0, 0.1))
    assert 'csv' in out
