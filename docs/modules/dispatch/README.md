# Economic Dispatch Module

## Problem
Optimize power generation dispatch to minimize costs while meeting demand and operational constraints.

## Method
- **Optimization Framework**: CVXPY for convex optimization
- **Objective Function**: Minimize total generation cost
- **Constraints**: Power balance, generator limits, ramp rates, storage SoC
- **Rolling Horizon**: Multi-period optimization with forecast integration

## Datasets
- Load forecasts from time series prediction modules
- Generator parameters (cost curves, limits, ramp rates)
- Storage system characteristics (capacity, SoC limits)

## Metrics
- Total dispatch cost
- Constraint violation analysis
- Generator utilization rates
- Storage SoC profiles

## Results
- **Dispatch Curves**: Power generation over time
- **Cost Breakdown**: Component-wise cost analysis
- **System Performance**: Constraint satisfaction and efficiency metrics

## Innovation
- **Multi-Period Optimization**: Rolling horizon dispatch planning
- **Storage Integration**: Battery energy storage optimization
- **Forecast Integration**: Closed-loop prediction and dispatch
- **Comprehensive Constraints**: Realistic operational limitations

## Limitations
- **Convex Assumptions**: Linear/quadratic cost functions
- **Deterministic Model**: No uncertainty handling
- **Computational Complexity**: Limited to medium-scale systems
- **Real-time Constraints**: Offline optimization only

## Usage
```bash
# Run economic dispatch with 24-hour horizon
python main.py --task dispatch-run --horizon 24
```

## Outputs
- **Results**: `experiments/results/dispatch/dispatch_result.json`
- **Schedule**: `experiments/results/dispatch/dispatch_schedule.csv`
- **Costs**: `experiments/results/dispatch/dispatch_costs.csv`
- **Figures**: `reports/figures/dispatch/*.png`
