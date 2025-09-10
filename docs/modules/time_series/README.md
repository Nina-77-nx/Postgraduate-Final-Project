# Time Series Forecasting Module (Planned)

## Problem
Forecast power system loads and renewable generation using multi-modal time series data.

## Method (Planned)
- **Statistical Models**: ARIMAX, VAR for baseline forecasting
- **Deep Learning**: LSTM, Transformer for advanced prediction
- **Multi-Modal Features**: Load, weather, calendar, lag features
- **Residual Diagnostics**: DW, ACF, PACF for model validation

## Datasets
- Load time series from `IEEE33_Load_*.csv`
- Weather data from `Weather_Data.csv`
- Calendar features (hour, day, season, holidays)

## Metrics (Planned)
- MAE, MAPE, RMSE, R²
- Residual diagnostics (DW, ACF, PACF)
- Feature importance analysis
- Multi-step ahead forecasting accuracy

## Results (Planned)
- **Statistical Baseline**: ARIMAX/VAR model performance
- **Deep Learning**: LSTM/Transformer advanced forecasting
- **Visualization**: Forecast curves, residual analysis

## Innovation (Planned)
- **Multi-Modal Integration**: Load, weather, and network data fusion
- **Deep Learning Integration**: State-of-the-art sequence models
- **Explainability**: SHAP values and feature importance
- **Closed-Loop Integration**: Forecast-driven optimization

## Limitations (Planned)
- **Data Requirements**: Large training datasets needed
- **Computational Complexity**: Deep learning training time
- **Interpretability**: Trade-off with model complexity
- **Real-time Constraints**: Model deployment considerations

## Usage (Planned)
```bash
# Run statistical baseline models
python main.py --task ts-baseline

# Run deep learning models
python main.py --task ts-dl
```

## Outputs (Planned)
- **Metrics**: `experiments/results/time_series/metrics_ts_*.csv`
- **Figures**: `reports/figures/time_series/*.png`

## Status
- **Implementation**: Planned (framework ready)
- **Priority**: High (core innovation component)
- **Dependencies**: Data generation complete, optimization framework ready
