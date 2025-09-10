# Changelog

All notable changes to this project will be documented in this file.

## [1.0.0] - 2025-08-21

### Added
- Project scaffold (configs/, src/, tests/, logs/, reports/) and unified CLI (T0, T2)
- Phase Identification module: baseline (OLS) and ours (Ridge/Lasso/MTL), imputation, plots (T3)
- Losses Prediction: OLS+White/GQ with WLS fallback; PCA/SVD + RF; diagnostics (T4)
- Markov Chain: state discretization, transition estimation, steady-state, heatmap (T5)
- State Estimation (DC): WLS with pseudo-measurements; robust Huber IRLS; figures (T6)
- Economic Dispatch: CVXPY model with storage; schedule/cost outputs and plots (T10)
- Impedance Classification: synthetic data, features; LR/GBDT/SVM with ROC/PR (T7)
- Unified plotting API and figure registry (report_assets.json) (T9)
- Documentation skeleton: final report outline and per-module docs (T11)
- Compliance & citation documents: LICENSE, CITATION.cff, REFERENCES.md; README reproducibility statement (T1)

### Changed
- Centralized configuration (configs/config.yaml) and removed hard-coded paths (T2)

### Fixed
- N/A (initial release)

### Docs
- Added reproducibility instructions, figure registry notes, and module READMEs.

[1.0.0]: https://example.com/releases/1.0.0
