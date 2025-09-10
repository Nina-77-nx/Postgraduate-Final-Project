# Phase Identification Module

## Problem
Identify consumer-to-phase mapping from aggregate phase measurements.

## Method
- Baseline OLS mapping by coefficient argmax
- Advanced: Ridge/Lasso/MultiTaskLasso; missing-value imputation options

## Datasets
- Prob1_Conso_Data.xlsx or synthetic fallback

## Metrics
- Error rate, confusion matrix; error vs noise curves

## Results (to be filled)
- Curves and confusion heatmaps

## Innovation
- Placeholder bullets:
- [ ] Unified pipeline with imputation and multiple regularizers
- [ ] Error-vs-noise diagnostics and plots

## Limitations
- Placeholder bullets:
- [ ] Sensitivity to measurement noise and aggregation errors
- [ ] Group structure approximation (MTL vs true group lasso)
