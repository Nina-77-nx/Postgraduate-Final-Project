# State Estimation Module

## Problem
Estimate power system states (voltage magnitudes and angles) from noisy measurements.

## Method
- **Baseline**: Weighted Least Squares (WLS) with DC power flow model
- **Pseudo-Measurements**: Soft and hard constraint integration
- **Robust Estimation**: Huber M-estimator for outlier resistance
- **Observability**: Analysis of measurement redundancy

## Datasets
- Synthetic measurements generated from IEEE 33-node system
- Network topology and measurement configurations
- Various noise and outlier scenarios

## Metrics
- State estimation accuracy (RMSE, MAE)
- Residual analysis and outlier detection
- Convergence performance
- Observability assessment

## Results
- **Baseline WLS**: Standard estimation with/without pseudo-measurements
- **Robust Estimation**: Huber method for outlier resistance
- **Visualization**: Estimation vs truth plots, residual histograms

## Innovation
- **Multi-Strategy Pseudo-Measurements**: Soft vs hard constraint comparison
- **Robust Estimation**: Automatic outlier detection and handling
- **DC Power Flow Integration**: Linearized model for computational efficiency
- **Comprehensive Diagnostics**: Residual analysis and observability assessment

## Limitations
- **DC Approximation**: Linearized power flow model
- **Measurement Assumptions**: Gaussian noise model
- **Network Size**: Limited to medium-scale systems
- **Real-time Constraints**: Offline analysis only

## Usage
```bash
# Run baseline WLS with different pseudo-measurement strategies
python main.py --task se-baseline

# Run robust estimation with Huber method
python main.py --task se-robust
```

## Outputs
- **Metrics**: `experiments/results/state_est/metrics_se_*.csv`
- **Figures**: `reports/figures/state_est/*.png`
