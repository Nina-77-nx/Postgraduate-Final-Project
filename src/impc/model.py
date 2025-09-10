"""Models and evaluation for impedance classification."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.preprocessing import StandardScaler, label_binarize
from sklearn.model_selection import train_test_split, StratifiedKFold
from sklearn.metrics import (
    accuracy_score, roc_auc_score, average_precision_score,
    confusion_matrix, roc_curve, precision_recall_curve
)
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.svm import SVC

from .data import FeederConfig, extract_features_labels
from ..core.config import get_config
from ..core.logger import get_logger
from ..core.utils import ensure_path

logger = get_logger(__name__)


def train_and_eval(models: List[str], n_samples: int = 1000, seed: int = 42) -> Dict:
    cfg = get_config()
    figs_dir = ensure_path(Path(cfg.get('output.figures_path', 'reports/figures')) / 'impc')
    out_dir = ensure_path(Path(cfg.get('output.results_path', 'experiments/results')) / 'impc')

    fc = FeederConfig(n_buses=6, n_samples=n_samples, seed=seed)
    X, y = extract_features_labels(fc)

    X_train, X_test, y_train, y_test = train_test_split(
        X.values, y.values, test_size=0.25, random_state=seed, stratify=y.values
    )
    scaler = StandardScaler()
    X_train = scaler.fit_transform(X_train)
    X_test = scaler.transform(X_test)

    n_classes = len(np.unique(y))
    y_test_bin = label_binarize(y_test, classes=list(range(n_classes)))

    results = []

    for name in models:
        if name == 'lr':
            clf = LogisticRegression(max_iter=200, multi_class='auto', random_state=seed)
        elif name == 'gbdt':
            clf = GradientBoostingClassifier(random_state=seed)
        elif name == 'svm':
            clf = SVC(kernel='rbf', probability=True, random_state=seed)
        else:
            raise ValueError(f'Unknown model: {name}')

        clf.fit(X_train, y_train)
        y_pred = clf.predict(X_test)
        y_proba = clf.predict_proba(X_test)

        acc = accuracy_score(y_test, y_pred)
        roc_auc = roc_auc_score(y_test_bin, y_proba, average='macro', multi_class='ovr')
        pr_auc = average_precision_score(y_test_bin, y_proba, average='macro')
        cm = confusion_matrix(y_test, y_pred)

        # Save confusion matrix
        cm_path = figs_dir / f'cm_{name}.png'
        plt.figure(figsize=(4, 4))
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', cbar=False)
        plt.title(f'Confusion Matrix - {name.upper()}')
        plt.xlabel('Predicted')
        plt.ylabel('True')
        plt.tight_layout()
        plt.savefig(cm_path, dpi=300)
        plt.close()

        # ROC and PR curves (macro-average)
        # Macro-average by averaging per-class curves (simple approach)
        fpr_list, tpr_list, pr_list, rc_list = [], [], [], []
        for k in range(n_classes):
            fpr, tpr, _ = roc_curve(y_test_bin[:, k], y_proba[:, k])
            prec, rec, _ = precision_recall_curve(y_test_bin[:, k], y_proba[:, k])
            fpr_list.append(fpr)
            tpr_list.append(tpr)
            pr_list.append(prec)
            rc_list.append(rec)
        # interpolate to common grid for macro plotting
        grid = np.linspace(0, 1, 200)
        tpr_avg = np.mean([np.interp(grid, f, t) for f, t in zip(fpr_list, tpr_list)], axis=0)
        pr_avg = np.mean([np.interp(grid, r[::-1], p[::-1]) for p, r in zip(pr_list, rc_list)], axis=0)

        roc_path = figs_dir / f'roc_{name}.png'
        pr_path = figs_dir / f'pr_{name}.png'
        plt.figure(figsize=(5, 4))
        plt.plot(grid, tpr_avg, label=f'{name.upper()} (AUC={roc_auc:.3f})')
        plt.plot([0, 1], [0, 1], 'k--', alpha=0.5)
        plt.xlabel('FPR')
        plt.ylabel('TPR')
        plt.title('Macro ROC')
        plt.legend()
        plt.tight_layout()
        plt.savefig(roc_path, dpi=300)
        plt.close()

        plt.figure(figsize=(5, 4))
        plt.plot(grid, pr_avg, label=f'{name.upper()} (AP={pr_auc:.3f})')
        plt.xlabel('Recall')
        plt.ylabel('Precision')
        plt.title('Macro PR')
        plt.legend()
        plt.tight_layout()
        plt.savefig(pr_path, dpi=300)
        plt.close()

        results.append({'model': name, 'accuracy': acc, 'roc_auc_macro': roc_auc, 'pr_auc_macro': pr_auc})

    res_df = pd.DataFrame(results)
    res_csv = out_dir / 'metrics_impc.csv'
    res_df.to_csv(res_csv, index=False)
    logger.info(f"Impedance classification metrics saved: {res_csv}")
    return {'csv': str(res_csv)}
