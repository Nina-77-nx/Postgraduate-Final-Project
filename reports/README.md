# Reports Directory

This directory contains all report-related files and figure generation scripts.

## Files

### `generate_chapter4_figures.py`
Generates all figures for Chapter 4 of the thesis:
- Figure 4.1: Phase Identification Error Rates vs Noise Level
- Figure 4.2: Losses Prediction Performance Comparison  
- Figure 4.3: Markov Chain Transition Matrix Heatmap
- Figure 4.4: State Estimation Error Distribution
- Figure 4.5: Economic Dispatch Cost Optimization
- Figure 4.6: Impedance Classification ROC Curves

**Usage:**
```bash
python reports/generate_chapter4_figures.py
```

### `generate_all_figures.py`
Master script that generates all figures across all modules by calling the main.py tasks.

**Usage:**
```bash
python reports/generate_all_figures.py
```

## Figures Directory Structure

```
reports/figures/
├── chapter4/          # Chapter 4 thesis figures
├── phase_id/          # Phase identification results
├── losses/            # Losses prediction results
├── markov/            # Markov chain analysis
├── state_estimation/  # State estimation results
├── impc/              # Impedance classification
├── dispatch/          # Economic dispatch results
└── time_series/       # Time series forecasting
```

## Output Formats

All figures are generated in both PNG (high resolution) and SVG (vector) formats for maximum compatibility.

## Configuration

Figure generation uses the following settings:
- DPI: 300 (high quality)
- Random seed: 42 (reproducible results)
- Style: seaborn-v0_8 with husl color palette
