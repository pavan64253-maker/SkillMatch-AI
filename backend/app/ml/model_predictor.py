"""Supervised ML model loader, compatibility predictor, and K-Means skill profiler."""

import json
import logging
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Optional

import joblib
import numpy as np

from app.core.config import get_settings
from app.ml.feature_engineering import FEATURE_NAMES

logger = logging.getLogger(__name__)

MODEL_FILE_MAP = {
    "Logistic Regression": "logistic_regression.joblib",
    "Random Forest": "random_forest.joblib",
    "Support Vector Machine": "svm.joblib",
}


class ModelNotTrainedError(RuntimeError):
    """Raised when required trained ML artifacts are missing or invalid."""


@lru_cache(maxsize=1)
def load_ml_bundle() -> Dict[str, Any]:
    """Load trained classifiers, scaler, K-Means bundle, and metadata from disk."""
    models_dir: Path = get_settings().ml_models_path
    if not models_dir.exists():
        raise ModelNotTrainedError(
            f"ML models directory '{models_dir}' does not exist. Run ml_project/train.py first."
        )

    scaler_path = models_dir / "scaler.joblib"
    if not scaler_path.exists():
        raise ModelNotTrainedError(
            "Feature scaler artifact (scaler.joblib) is missing. Run ml_project/train.py first."
        )

    models: Dict[str, Any] = {}
    for display_name, filename in MODEL_FILE_MAP.items():
        path = models_dir / filename
        if path.exists():
            models[display_name] = joblib.load(path)

    if not models:
        raise ModelNotTrainedError(
            "No supervised ML models found in ml_project/models. Run ml_project/train.py first."
        )

    kmeans_bundle = None
    kmeans_path = models_dir / "kmeans_clusters.joblib"
    if kmeans_path.exists():
        kmeans_bundle = joblib.load(kmeans_path)

    metadata = {}
    meta_path = models_dir / "model_metadata.json"
    if meta_path.exists():
        metadata = json.loads(meta_path.read_text(encoding="utf-8"))

    background_sample = None
    bg_path = models_dir / "shap_background.joblib"
    if bg_path.exists():
        background_sample = joblib.load(bg_path)

    return {
        "models": models,
        "scaler": joblib.load(scaler_path),
        "kmeans_bundle": kmeans_bundle,
        "metadata": metadata,
        "background_sample": background_sample,
    }


def reload_ml_bundle() -> None:
    """Invalidate cached ML artifacts after retraining."""
    load_ml_bundle.cache_clear()


def _resolve_model_name(requested: Optional[str], available: Dict[str, Any]) -> str:
    if requested and requested in available:
        return requested
    aliases = {
        "logistic_regression": "Logistic Regression",
        "lr": "Logistic Regression",
        "random_forest": "Random Forest",
        "rf": "Random Forest",
        "svm": "Support Vector Machine",
    }
    if requested and requested.lower() in aliases:
        mapped = aliases[requested.lower()]
        if mapped in available:
            return mapped
    if "Random Forest" in available:
        return "Random Forest"
    return next(iter(available.keys()))


def predict_compatibility(
    feature_vector: np.ndarray,
    feature_dict: Dict[str, float],
    requested_model: Optional[str] = "Random Forest",
) -> Dict[str, Any]:
    """Run supervised ML prediction and compute transparent compatibility score."""
    if feature_vector.ndim != 2 or feature_vector.shape[1] != len(FEATURE_NAMES):
        raise ValueError(
            f"Invalid feature vector shape {feature_vector.shape}; expected (1, {len(FEATURE_NAMES)})."
        )
    if np.isnan(feature_vector).any() or np.isinf(feature_vector).any():
        raise ValueError("Feature vector contains NaN or Inf values.")

    bundle = load_ml_bundle()
    models = bundle["models"]
    scaler = bundle["scaler"]

    model_name = _resolve_model_name(requested_model, models)
    model = models[model_name]

    # Logistic Regression and SVM use StandardScaler; Random Forest trained on unscaled or scaled consistently
    # Wait: In our pipeline we save whether a model expects scaled input in metadata, defaulting LR/SVM -> scaled.
    scaled_models = set(bundle["metadata"].get("scaled_models", ["Logistic Regression", "Support Vector Machine"]))
    model_input = scaler.transform(feature_vector) if model_name in scaled_models else feature_vector

    pred_class = int(model.predict(model_input)[0])
    if hasattr(model, "predict_proba"):
        prob_match = float(model.predict_proba(model_input)[0][1])
    elif hasattr(model, "decision_function"):
        decision = float(model.decision_function(model_input)[0])
        prob_match = float(1.0 / (1.0 + np.exp(-decision)))
    else:
        prob_match = float(pred_class)

    # Also compute predictions across all trained models for transparency
    all_model_predictions: Dict[str, Dict[str, Any]] = {}
    for name, mdl in models.items():
        inp = scaler.transform(feature_vector) if name in scaled_models else feature_vector
        cls_val = int(mdl.predict(inp)[0])
        if hasattr(mdl, "predict_proba"):
            p_val = float(mdl.predict_proba(inp)[0][1])
        else:
            p_val = float(cls_val)
        all_model_predictions[name] = {
            "binary_prediction": cls_val,
            "probability": round(p_val, 4),
            "label": "Compatible" if cls_val == 1 else "Low Compatibility",
        }

    # Transparent compatibility score (0-100):
    # Weighted blend of supervised ML probability (45%), required skill match ratio (30%),
    # Sentence-BERT semantic similarity (15%), and TF-IDF similarity (10%).
    req_ratio = feature_dict["required_skill_match_ratio"]
    sem_sim = feature_dict["semantic_similarity"]
    tfidf_sim = feature_dict["tfidf_similarity"]

    compatibility_score = round(
        100.0 * (0.45 * prob_match + 0.30 * req_ratio + 0.15 * sem_sim + 0.10 * tfidf_sim),
        2,
    )
    compatibility_score = float(np.clip(compatibility_score, 0.0, 100.0))

    if compatibility_score >= 70.0 and req_ratio >= 0.5:
        tier_label = "Strong Match"
    elif compatibility_score >= 45.0:
        tier_label = "Moderate Match"
    else:
        tier_label = "Low Match"

    return {
        "model_name": model_name,
        "binary_prediction": pred_class,
        "model_prediction": tier_label,
        "model_confidence": round(prob_match, 4),
        "compatibility_score": compatibility_score,
        "all_model_predictions": all_model_predictions,
        "score_formula": {
            "ml_probability_weight": 0.45,
            "required_skill_ratio_weight": 0.30,
            "semantic_similarity_weight": 0.15,
            "tfidf_similarity_weight": 0.10,
            "description": (
                "Compatibility Score (0-100) combines supervised ML match probability (45%), "
                "required skill coverage (30%), Sentence-BERT semantic similarity (15%), and TF-IDF cosine similarity (10%)."
            ),
        },
    }


def predict_resume_cluster(skills: List[str], resume_text: str) -> Optional[Dict[str, Any]]:
    """Assign a candidate resume to its nearest K-Means skill profile cluster."""
    try:
        bundle = load_ml_bundle()
    except ModelNotTrainedError:
        return None

    kmeans_bundle = bundle.get("kmeans_bundle")
    if not kmeans_bundle:
        return None

    vectorizer = kmeans_bundle["vectorizer"]
    kmeans = kmeans_bundle["kmeans"]
    cluster_labels = kmeans_bundle["cluster_labels"]
    cluster_top_terms = kmeans_bundle.get("cluster_top_terms", {})

    skill_text = " ".join(s.lower().replace(" ", "_") for s in skills)
    combined = f"{skill_text} {resume_text[:1500].lower()}"
    vec = vectorizer.transform([combined])
    cluster_id = int(kmeans.predict(vec)[0])

    return {
        "cluster_id": cluster_id,
        "cluster_label": cluster_labels.get(str(cluster_id), cluster_labels.get(cluster_id, f"Cluster {cluster_id}")),
        "top_terms": cluster_top_terms.get(str(cluster_id), cluster_top_terms.get(cluster_id, [])),
    }
