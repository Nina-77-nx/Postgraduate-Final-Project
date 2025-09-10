# References and Attribution

This project re-engineers and extends teaching materials on smart grid analytics. We acknowledge the following sources and assets:

## Teaching Materials (used for learning and example data only)
- Lab handouts and PDFs in the repository (Phase Identification, State Estimation, Time Series, Losses, Markov Chain). These documents are included for reference purposes.
- Example Excel datasets: `DASG_Prob2_new.xlsx`, `IEEE33-TimeSeries.xlsx`, `Prob1_Conso_Data.xlsx`.

If any reference is missing or misattributed, please open an issue; we will update promptly.

## Open-source Libraries
- Python scientific stack: NumPy, SciPy, pandas, matplotlib, seaborn
- Modeling and ML: scikit-learn, statsmodels, PyTorch (optional), cvxpy
- Visualization: matplotlib, seaborn, (optional) plotly
- Tooling: pyyaml, tqdm, pytest

## Contribution Statement (Re-engineering and New Work)
- Overall codebase: > 70% newly authored or heavily rewritten.
- Engineering structure (src/, configs/, tests/, CLI, logging, config management): 100% new.
- Time series module (baseline + DL scaffolding): newly implemented integration.
- Losses prediction (feature building, diagnostics, WLS/GLS fallback): re-implemented.
- Markov chain (state discretization, transition estimation, steady-state analysis): re-implemented.
- State estimation (DC WLS, pseudo-measurements, robust Huber): entirely new DC formulation in this repo.
- Impedance classification (data synthesis, features, models): entirely new.
- Unified visualization and asset registry: entirely new.

## Data Usage
All datasets included or referenced are intended for research and teaching. If redistribution of certain files is restricted by their original licenses, please obtain them from the original sources and place them in `data/raw/` as documented in README.
