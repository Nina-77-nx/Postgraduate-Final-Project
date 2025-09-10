# Smart Grid Data Analytics Project

Smart Grid Analysis System Based on Multi-modal Time Series Prediction and Optimization Dispatch

## Project Overview

This project is a refactoring and innovation of the original smart grid data analytics project, with the following main objectives:

1. **Engineering Refactoring**: Refactor the original script code into a maintainable and reproducible engineering project
2. **Technical Innovation**: Introduce multi-modal data fusion and deep learning time series prediction
3. **System Integration**: Implement a closed-loop system of prediction and optimization dispatch

## Project Structure

```
smart_grid_analytics/
├── src/                    # Source code
│   ├── core/              # Core utility modules
│   ├── data/              # Data processing modules
│   ├── models/            # Model modules
│   ├── evaluation/        # Evaluation modules
│   └── visualization/     # Visualization modules
├── configs/               # Configuration files
├── data/                  # Data files
│   ├── raw/              # Raw data
│   ├── processed/        # Processed data
│   └── external/         # External data
├── experiments/           # Experimental results
├── reports/              # Reports and figures
├── tests/                # Test files
├── logs/                 # Log files
├── main.py               # Main entry point
└── requirements.txt      # Dependency list
```

## Quick Start

### 1. Environment Setup

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or venv\\Scripts\\activate  # Windows

# Install dependencies
pip install -r requirements.txt
```

### 2. Environment Validation

```bash
# Validate environment and dependencies
python main.py --task validate
```

### 3. Run Tests

```bash
# Run basic smoke tests
python -m pytest tests/test_smoke.py -v
```

### 4. Execute Tasks

```bash
# Run baseline algorithms
python main.py --task run-baseline

# Run improved algorithms  
python main.py --task run-ours

# Run time series baseline models (ARIMAX/VAR)
python main.py --task ts-baseline

# Run time series deep learning models (LSTM/Transformer)
python main.py --task ts-dl
```

## Core Features

### 1. Baseline Algorithm Modules
- **Power Flow Calculation**: Admittance matrix construction, power grid state analysis
- **State Estimation**: Power grid state estimation based on measurement data
- **Loss Prediction**: Power grid loss prediction and analysis
- **Time Series Analysis**: Traditional statistical methods for time series prediction
- **Markov Chain Analysis**: Power grid state transition analysis

### 2. Innovation Modules
- **Multi-modal Data Fusion**: Integrate load, weather, calendar, and other multi-source data
- **Deep Learning Prediction**: LSTM/Transformer time series prediction models
- **Optimization Dispatch Integration**: Power grid optimization dispatch based on predictions
- **Explainability Analysis**: Model interpretation and feature importance analysis

### 3. Evaluation and Visualization
- **Unified Evaluation Framework**: MAE, MAPE, RMSE, R² and other metrics
- **Comparative Analysis**: Baseline vs improved algorithm performance comparison
- **Visualization Output**: Prediction curves, residual analysis, feature importance charts

## Configuration

All configuration parameters are centralized in `configs/config.yaml`:

```yaml
# Main configuration items
project:
  random_seed: 42           # Random seed for reproducibility

network:
  network_factor: 100       # Network parameter adjustment factor
  cos_phi: 0.95            # Power factor

time_series:
  training_period: 24       # Training period
  forecast_period: 12       # Forecast period
  
deep_learning:
  model_type: "LSTM"        # Model type
  hidden_size: 64          # Hidden layer size
  epochs: 100              # Training epochs
```

## Development Guide

### Code Standards
- Follow PEP8 code style
- Use type annotations (typing)
- English docstrings and comments
- Keep functions concise and clear

### Testing
```bash
# Run all tests
python -m pytest tests/ -v

# Run specific tests
python -m pytest tests/test_smoke.py -v
```

### Logging
- All logs are uniformly output to the `logs/` directory
- Support both console and file output
- Log level can be adjusted through configuration

## Contributing Guidelines

1. Follow project code standards
2. Add corresponding tests for new features
3. Update documentation and configuration instructions
4. Ensure all tests pass

## License

MIT License - See LICENSE file for details

## Citation

If you use this project, please cite:

```bibtex
@software{smart_grid_analytics,
  title={Smart Grid Analytics with Multimodal Time Series Prediction},
  author={Graduate Student},
  year={2024},
  version={1.0.0}
}
```

## Contact

- Project Repository: [GitHub Repository]
- Issue Feedback: [Issues Page]

## Reproducibility Statement

All experiments in this project can be reproduced locally with one-click commands:

1) Environment and Dependencies

```bash
python -m venv venv
source venv/bin/activate  # For Windows, use venv\Scripts\activate
pip install -r requirements.txt
```

2) Data Preparation

- If using teaching example data, please place the following files in `data/raw/`:
  - `DASG_Prob2_new.xlsx`
  - `IEEE33-TimeSeries.xlsx`
  - `Prob1_Conso_Data.xlsx`
- If missing, some modules will automatically generate synthetic data for quick execution (e.g., Markov, Impedance Classification).

3) One-click Execution (Baseline and Ours)

```bash
# Time Series: Statistical baseline and DL
python main.py --task ts-baseline
python main.py --task ts-dl

# Loss Prediction: Baseline (OLS+White/GQ) and Ours (PCA/Linear, RF)
python main.py --task losses-baseline
python main.py --task losses-ours

# Markov Chain (state discretization + transition matrix + steady state)
python main.py --task mc-run

# State Estimation: WLS and Huber robust
python main.py --task se-baseline
python main.py --task se-robust

# Dispatch Optimization (example data → optimization → evaluation → visualization)
python main.py --task dispatch-run --horizon 24

# Phase Identification: OLS vs Ridge/Lasso/MTL
python main.py --task phaseid-baseline
python main.py --task phaseid-ours

# Impedance Classification: LR/GBDT/SVM
python main.py --task impc-run
```

4) Results and Figure Locations

- Metrics/tables: `experiments/results/**`
- Figures (directly usable in papers): `reports/figures/**` (PNG/SVG), uniformly generated through plotting API, with generation scripts and parameters recorded in `reports/report_assets.json`.

5) Randomness and Reproducibility

- Global random seed `seed=42`, set in `configs/config.yaml` and `src/core/config.py`; uniformly use interfaces like `numpy.random`/`torch.manual_seed`.

## Attribution and Changes

- This project has undergone engineering refactoring and expansion of the original teaching scripts, with overall rewrite/new addition ratio **> 70%**. Main additions and rewrites include:
  - Unified directory structure, configuration management, logging system, CLI, one-click execution scripts, and testing framework
  - Multi-modal time series prediction (statistical + DL framework interface) and unified evaluation
  - Loss prediction (feature construction, heteroskedasticity testing and WLS/GLS fallback, residual diagnostic plots)
  - Markov chain (state discretization, transition matrix, steady-state distribution, heatmaps)
  - State estimation (DC WLS, pseudo-measurements hard/soft, Huber robust estimation)
  - Dispatch optimization (CVXPY, including result storage and visualization)
  - Impedance classification (synthetic data, feature engineering, multi-model comparison and ROC/PR)
  - Unified plotting API and figure asset indexing (report_assets.json)

- References and third-party libraries please see `REFERENCES.md`; teaching data is only used for research and teaching examples, and we do not advocate redistribution of data with copyright restrictions.
