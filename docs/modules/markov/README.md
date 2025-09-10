# Markov Chain Analysis Module

## Problem
Model load state transitions and analyze steady-state behavior in power systems.

## Method
- **State Definition**: K-means clustering or equal-width binning for load discretization
- **Transition Matrix**: Maximum likelihood estimation of state transition probabilities
- **Steady-State Analysis**: Eigenvalue decomposition for steady-state distribution
- **Validation**: Comparison with empirical state frequencies

## Datasets
- Load time series from `Expanded_Load_Train.csv` or `IEEE33_Load_*.csv`
- Multi-node load patterns for comprehensive state analysis

## Metrics
- State transition probabilities
- Steady-state distribution
- Convergence analysis
- State frequency validation

## Results
- **Transition Matrix**: Heatmap visualization of state transitions
- **Steady-State**: Comparison with empirical distribution
- **State Analysis**: Peak/off-peak/valley load patterns

## Innovation
- **Multi-Node State Modeling**: Capturing system-wide load patterns
- **Robust State Definition**: K-means vs binning comparison
- **Steady-State Validation**: Empirical vs theoretical distribution
- **Visualization**: Intuitive heatmap and comparison plots

## Limitations
- **State Granularity**: Trade-off between detail and computational complexity
- **Temporal Dependencies**: Assumes Markov property (memoryless)
- **Load Aggregation**: May miss individual load patterns
- **Seasonal Effects**: Limited to short-term analysis

## Usage
```bash
# Run Markov chain analysis with default parameters
python main.py --task mc-run
```

## Outputs
- **Transition Matrix**: `experiments/results/markov/transition_matrix.csv`
- **State Sequence**: `experiments/results/markov/state_sequence.csv`
- **Metrics**: `experiments/results/markov/metrics_mc.json`
- **Figures**: `reports/figures/markov/transition_heatmap.png`, `reports/figures/markov/steady_vs_empirical.png`
