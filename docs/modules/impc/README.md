# Impedance Classification Module

## Problem
Classify power line impedance characteristics using synthetic power flow features.

## Method
- **Feature Engineering**: Voltage drops, angle differences, power flow patterns
- **Classification Models**: Logistic Regression, Gradient Boosting, Support Vector Machine
- **Evaluation**: ROC curves, Precision-Recall curves, Confusion matrices
- **Synthetic Data**: Realistic power flow scenarios with known impedance classes

## Datasets
- Synthetic power flow data with known impedance characteristics
- Multiple scenarios covering different network conditions
- Balanced dataset for fair classification evaluation

## Metrics
- Accuracy, Precision, Recall, F1-score
- ROC-AUC, Precision-Recall AUC
- Confusion matrix analysis
- Feature importance ranking

## Results
- **Multi-Model Comparison**: LR, GBDT, SVM performance comparison
- **Comprehensive Evaluation**: ROC, PR curves, confusion matrices
- **Feature Analysis**: Importance ranking and interpretability

## Innovation
- **Synthetic Data Generation**: Realistic power flow scenarios
- **Multi-Model Ensemble**: Combining different classification approaches
- **Comprehensive Evaluation**: Multiple metrics and visualizations
- **Feature Engineering**: Domain-specific power system features

## Limitations
- **Synthetic Data**: May not capture all real-world complexities
- **Feature Dependencies**: Requires complete power flow information
- **Class Balance**: Assumes balanced impedance distributions
- **Scalability**: Limited to medium-scale networks

## Usage
```bash
# Run impedance classification with all models
python main.py --task impc-run
```

## Outputs
- **Metrics**: `experiments/results/impc/metrics_impc.csv`
- **Figures**: 
  - `reports/figures/impc/cm_*.png` (Confusion matrices)
  - `reports/figures/impc/roc_*.png` (ROC curves)
  - `reports/figures/impc/pr_*.png` (Precision-Recall curves)
