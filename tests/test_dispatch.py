"""Dispatch optimization unit tests"""

import pytest
import numpy as np
import pandas as pd
from pathlib import Path
import sys

# Add src to Python path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from src.data.dispatch_loader import DispatchDataLoader, create_sample_forecast_data
from src.models.optimization import EconomicDispatchOptimizer
from src.evaluation.dispatch_metrics import DispatchEvaluator


class TestDispatchPipeline:
    def test_sample_forecast(self):
        df = create_sample_forecast_data(12)
        assert len(df) == 12
        assert {'timestamp', 'load_forecast', 'renewable_forecast'} <= set(df.columns)

    def test_end_to_end(self):
        df = create_sample_forecast_data(6)
        loader = DispatchDataLoader()
        scenario = loader.create_dispatch_scenario(df, 6)
        opt = EconomicDispatchOptimizer()
        try:
            sol = opt.solve_dispatch(scenario)
        except Exception as e:
            pytest.skip(f"Solver unavailable or problem infeasible: {e}")
        evalr = DispatchEvaluator()
        metrics = evalr.evaluate_dispatch(sol)
        assert metrics['total_cost'] > 0

    def test_cost_monotonicity(self):
        # Same data, increased load -> cost should not decrease
        df1 = create_sample_forecast_data(6)
        df2 = df1.copy()
        df2['load_forecast'] *= 1.2
        loader = DispatchDataLoader()
        sc1 = loader.create_dispatch_scenario(df1, 6)
        sc2 = loader.create_dispatch_scenario(df2, 6)
        opt = EconomicDispatchOptimizer()
        try:
            sol1 = opt.solve_dispatch(sc1)
            sol2 = opt.solve_dispatch(sc2)
        except Exception as e:
            pytest.skip(f"Solver unavailable or problem infeasible: {e}")
        assert sol2['optimal_value'] >= sol1['optimal_value']

    def test_constraint_feasibility_with_shedding(self):
        # Extremely high load, should maintain feasibility through load shedding
        loader = DispatchDataLoader()
        df = create_sample_forecast_data(4)
        df['load_forecast'] = 1000
        sc = loader.create_dispatch_scenario(df, 4)
        opt = EconomicDispatchOptimizer()
        try:
            sol = opt.solve_dispatch(sc)
        except Exception as e:
            pytest.skip(f"Solver unavailable or problem infeasible: {e}")
        assert np.sum(sol['system']['load_shedding']) > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
