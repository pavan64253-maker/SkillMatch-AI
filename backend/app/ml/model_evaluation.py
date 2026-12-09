"""Utilities for loading genuine ML evaluation artifacts and comparison summaries."""

import json
import logging
from pathlib import Path
from typing import Any, Dict, List

from app.core.config import get_settings

logger = logging.getLogger(__name__)


def load_evaluation_artifacts() -> Dict[str, Any]:
    """Load real evaluation metrics produced by ml_project/train.py and evaluate.py."""
    outputs_dir: Path = get_settings().ml_outputs_path
    eval_path = outputs_dir / "evaluation_results.json"

    if not eval_path.exists():
        return {
            "available": False,
            "message": "ML evaluation artifacts not found. Run ml_project/train.py to train and evaluate models.",
            "models": [],
            "dataset_info": {},
            "charts": [],
        }

    data = json.loads(eval_path.read_text(encoding="utf-8"))
    data["available"] = True

    chart_files: List[Dict[str, str]] = []
    for png_name, title in [
        ("model_comparison.png", "ML Model Metrics Comparison"),
        ("confusion_matrices.png", "Held-Out Test Confusion Matrices"),
        ("feature_importance.png", "Random Forest Feature Importance"),
        ("shap_summary.png", "SHAP Global Feature Impact"),
        ("kmeans_clusters.png", "K-Means Candidate Profile Clusters"),
    ]:
        if (outputs_dir / png_name).exists():
            chart_files.append({"filename": png_name, "title": title, "url": f"/api/ml/charts/{png_name}"})
    data["charts"] = chart_files
    return data
