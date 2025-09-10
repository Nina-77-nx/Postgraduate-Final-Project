# Losses Prediction Module

## Problem
Predict power losses in distribution networks using load data and network topology.

## Method
- **Baseline**: OLS regression with heteroskedasticity diagnostics (White/Goldfeld-Quandt tests)
- **Advanced**: PCA/SVD dimensionality reduction + Linear Regression/Random Forest
- **Robust**: WLS/GLS fallback for heteroskedastic data

## Datasets
- Network topology from `DASG_Prob2_new.xlsx` or `IEEE33_Network.csv`
- Load data from training/test sheets or generated scenarios

## Metrics
- MAE, MAPE, RMSE, R²
- Residual diagnostics (heteroskedasticity tests)
- Feature importance (for tree-based models)

## Results
- **Baseline**: OLS with residual diagnostics
- **Advanced**: PCA+Linear and Random Forest comparisons
- **Visualization**: Residual vs fitted plots, Q-Q plots, histograms

## Innovation
- **Multi-modal Feature Engineering**: Network topology + load patterns
- **Robust Diagnostics**: Automatic heteroskedasticity detection and correction
- **Dimensionality Reduction**: PCA/SVD for high-dimensional network features
- **Ensemble Methods**: Combining linear and non-linear approaches

## Limitations
- **Network Assumptions**: DC power flow approximation
- **Feature Dependencies**: Requires complete network topology
- **Scalability**: PCA computation for large networks
- **Interpretability**: Trade-off with model complexity

## Usage
```bash
# Run baseline OLS with diagnostics
python main.py --task losses-baseline

# Run advanced methods (PCA+Linear, Random Forest)
python main.py --task losses-ours
```

## Outputs
- **Metrics**: `experiments/results/losses/metrics_*.csv`
- **Predictions**: `experiments/results/losses/predictions_*.csv`
- **Figures**: `reports/figures/losses/*.png`
