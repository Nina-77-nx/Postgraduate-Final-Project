# Reproducibility Recipes

This document maps CLI commands to expected outputs (files/figures) and notes. Paths are read from `configs/config.yaml`.

## Time Series
- Baseline:
  - Command: `python main.py --task ts-baseline`
  - Outputs: `experiments/results/time_series/*` (to be added), `reports/figures/time_series/*`
- Deep Learning:
  - Command: `python main.py --task ts-dl`
  - Outputs: `experiments/results/time_series/*`, `reports/figures/time_series/*`

## Losses Prediction
- Baseline (OLS + White/GQ + WLS):
  - Command: `python main.py --task losses-baseline`
  - Outputs: `experiments/results/losses/metrics_losses_baseline.csv`,
    `reports/figures/losses/baseline_resid_fitted.png`,
    `reports/figures/losses/baseline_resid_hist.png`,
    `reports/figures/losses/baseline_qq.png`
- Ours (PCA/Linear & RF):
  - Command: `python main.py --task losses-ours`
  - Outputs: `experiments/results/losses/metrics_losses_ours_pca_linear.csv`,
    `experiments/results/losses/metrics_losses_ours_rf.csv`,
    `reports/figures/losses/ours_pca_linear_resid_fitted.png`,
    `reports/figures/losses/ours_rf_resid_fitted.png`

## Markov Chain
- Command: `python main.py --task mc-run`
- Outputs: `experiments/results/markov/transition_matrix.csv`,
  `experiments/results/markov/state_sequence.csv`,
  `experiments/results/markov/metrics_mc.json`,
  `reports/figures/markov/transition_heatmap.png`,
  `reports/figures/markov/steady_vs_empirical.png`

## State Estimation (DC)
- Baseline WLS:
  - Command: `python main.py --task se-baseline`
  - Outputs: `experiments/results/state_est/metrics_se_baseline_none.csv`,
    `experiments/results/state_est/metrics_se_baseline_soft.csv`,
    `reports/figures/state_est/baseline_none_est_vs_truth.png`,
    `reports/figures/state_est/baseline_none_resid_hist.png`
- Robust Huber:
  - Command: `python main.py --task se-robust`
  - Outputs: `experiments/results/state_est/metrics_se_robust.csv`,
    `reports/figures/state_est/robust_est_vs_truth.png`

## Economic Dispatch
- Command: `python main.py --task dispatch-run --horizon 24`
- Outputs: `experiments/results/dispatch_result_<ts>.json`,
  `experiments/results/dispatch_result_<ts>_schedule.csv`,
  `experiments/results/dispatch_result_<ts>_costs.csv`,
  `reports/figures/dispatch/dispatch_curves_<ts>.png`,
  `reports/figures/dispatch/cost_breakdown_<ts>.png`,
  `reports/figures/dispatch/system_performance_<ts>.png`

## Phase Identification
- Baseline:
  - Command: `python main.py --task phaseid-baseline`
  - Outputs: `experiments/results/phase_id/metrics_baseline.csv`,
    `reports/figures/phase_id/baseline_error_vs_noise.png`
- Ours (ridge/lasso/mtl):
  - Command: `python main.py --task phaseid-ours`
  - Outputs: `experiments/results/phase_id/metrics_ours_*.csv`,
    `reports/figures/phase_id/ours_error_vs_noise.png`

## Impedance Classification
- Command: `python main.py --task impc-run`
- Outputs: `experiments/results/impc/metrics_impc.csv`,
  `reports/figures/impc/cm_*.png`,
  `reports/figures/impc/roc_*.png`,
  `reports/figures/impc/pr_*.png`
