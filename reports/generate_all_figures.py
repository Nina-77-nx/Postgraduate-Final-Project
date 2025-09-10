#!/usr/bin/env python3
"""Generate all figures for the Smart Grid Data Analytics project

This script ensures all figures are generated with consistent styling and quality.
"""

import subprocess
import sys
from pathlib import Path
import json
import logging

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def run_task(task_name: str, extra_args: str = "") -> bool:
    """Run a specific task and return success status."""
    cmd = f"python main.py --task {task_name}"
    if extra_args:
        cmd += f" {extra_args}"
    
    logger.info(f"Running: {cmd}")
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            logger.info(f"[SUCCESS] {task_name} completed successfully")
            return True
        else:
            logger.error(f"[FAILED] {task_name} failed: {result.stderr}")
            return False
    except Exception as e:
        logger.error(f"[ERROR] {task_name} failed with exception: {e}")
        return False


def check_figures_exist() -> dict:
    """Check which figures exist and which are missing."""
    figures_dir = Path("reports/figures")
    expected_figures = {
        "phase_id": [
            "baseline_error_vs_noise.png",
            "ours_error_vs_noise.png"
        ],
        "losses": [
            "baseline_resid_fitted.png",
            "baseline_resid_hist.png", 
            "baseline_qq.png",
            "ours_pca_linear_resid_fitted.png",
            "ours_rf_resid_fitted.png"
        ],
        "markov": [
            "transition_heatmap.png",
            "steady_vs_empirical.png"
        ],
        "state_estimation": [
            "baseline_none_est_vs_truth.png",
            "baseline_none_resid_hist.png",
            "robust_est_vs_truth.png"
        ],
        "impc": [
            "cm_lr.png", "cm_gbdt.png", "cm_svm.png",
            "roc_lr.png", "roc_gbdt.png", "roc_svm.png",
            "pr_lr.png", "pr_gbdt.png", "pr_svm.png"
        ],
        "dispatch": [
            "dispatch_curves.png",
            "cost_breakdown.png",
            "system_performance.png"
        ],
        "time_series": [
            "baseline_forecast.png",
            "baseline_residuals.png",
            "dl_forecast.png",
            "dl_residuals.png"
        ]
    }
    
    status = {}
    for module, figures in expected_figures.items():
        module_dir = figures_dir / module
        status[module] = {
            "exists": [],
            "missing": [],
            "total": len(figures)
        }
        
        for figure in figures:
            if (module_dir / figure).exists():
                status[module]["exists"].append(figure)
            else:
                status[module]["missing"].append(figure)
    
    return status


def generate_missing_figures() -> None:
    """Generate missing figures by running appropriate tasks."""
    logger.info("=" * 60)
    logger.info("Generating missing figures")
    logger.info("=" * 60)
    
    # Define task mapping for figure generation
    task_mapping = {
        "phase_id": ["phaseid-baseline", "phaseid-ours"],
        "losses": ["losses-baseline", "losses-ours"],
        "markov": ["mc-run"],
        "state_estimation": ["se-baseline", "se-robust"],
        "impc": ["impc-run"],
        "dispatch": ["dispatch-run --horizon 24"],
        "time_series": ["ts-baseline", "ts-dl"]
    }
    
    # Check current status
    status = check_figures_exist()
    
    # Generate missing figures
    for module, tasks in task_mapping.items():
        missing_count = len(status[module]["missing"])
        if missing_count > 0:
            logger.info(f"Generating figures for {module} ({missing_count} missing)")
            for task in tasks:
                if task.startswith("ts-"):
                    logger.info(f"Skipping {task} (not implemented yet)")
                    continue
                run_task(task)
        else:
            logger.info(f"[COMPLETE] {module}: All figures exist")
    
    logger.info("Figure generation completed")


def create_figure_summary() -> None:
    """Create a summary of all figures."""
    status = check_figures_exist()
    
    total_figures = 0
    total_existing = 0
    total_missing = 0
    
    logger.info("=" * 60)
    logger.info("FIGURE SUMMARY")
    logger.info("=" * 60)
    
    for module, info in status.items():
        existing = len(info["exists"])
        missing = len(info["missing"])
        total = info["total"]
        
        total_figures += total
        total_existing += existing
        total_missing += missing
        
        if missing == 0:
            status_icon = "[COMPLETE]"
        elif existing > 0:
            status_icon = "[PARTIAL]"
        else:
            status_icon = "[MISSING]"
        
        logger.info(f"{status_icon} {module}: {existing}/{total} figures exist")
        
        if missing > 0:
            for fig in info["missing"]:
                logger.info(f"    Missing: {fig}")
    
    logger.info("=" * 60)
    logger.info(f"TOTAL: {total_existing}/{total_figures} figures exist ({total_missing} missing)")
    logger.info("=" * 60)


def main():
    """Main function to generate all figures."""
    logger.info("Smart Grid Data Analytics - Figure Generation")
    logger.info("=" * 60)
    
    # Check current status
    create_figure_summary()
    
    # Ask user if they want to generate missing figures
    response = input("\nGenerate missing figures? (y/n): ").lower().strip()
    if response in ['y', 'yes']:
        generate_missing_figures()
        logger.info("\nFinal status:")
        create_figure_summary()
    else:
        logger.info("Figure generation skipped")


if __name__ == "__main__":
    main()
