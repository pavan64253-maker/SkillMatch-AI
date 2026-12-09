"""SHAP-based Explainable AI for supervised resume-to-job compatibility predictions."""

import logging
from typing import Any, Dict, List

import numpy as np

from app.ml.feature_engineering import FEATURE_LABELS, FEATURE_NAMES
from app.ml.model_predictor import load_ml_bundle

logger = logging.getLogger(__name__)


def _extract_positive_class_shap(shap_vals: Any, n_features: int) -> np.ndarray:
    """Normalize SHAP output across SHAP versions and binary/single-output shapes."""
    if isinstance(shap_vals, list):
        arr = np.asarray(shap_vals[1] if len(shap_vals) > 1 else shap_vals[0])
    else:
        arr = np.asarray(shap_vals)

    if arr.ndim == 3:
        # (n_samples, n_features, n_classes)
        return arr[0, :, 1] if arr.shape[2] > 1 else arr[0, :, 0]
    if arr.ndim == 2:
        return arr[0, :n_features]
    return arr.ravel()[:n_features]


def compute_shap_explanation(
    model_name: str,
    feature_vector: np.ndarray,
    feature_dict: Dict[str, float],
    matched_skills: List[str],
    missing_skills: List[str],
    model_prediction: str,
) -> Dict[str, Any]:
    """Compute per-feature SHAP contributions and generate human-readable explanation."""
    bundle = load_ml_bundle()
    models = bundle["models"]
    scaler = bundle["scaler"]
    background = bundle.get("background_sample")
    scaled_models = set(bundle["metadata"].get("scaled_models", ["Logistic Regression", "Support Vector Machine"]))

    model = models[model_name]
    is_scaled = model_name in scaled_models
    sample_input = scaler.transform(feature_vector) if is_scaled else feature_vector

    shap_contributions: List[float] = [0.0] * len(FEATURE_NAMES)
    base_value = 0.5
    shap_method = "unavailable"

    try:
        import shap

        bg_data = background if background is not None else np.zeros((1, len(FEATURE_NAMES)))
        bg_input = scaler.transform(bg_data) if is_scaled else bg_data

        if model_name == "Random Forest":
            explainer = shap.TreeExplainer(model)
            sv = explainer.shap_values(sample_input)
            shap_contributions = _extract_positive_class_shap(sv, len(FEATURE_NAMES)).tolist()
            ev = explainer.expected_value
            if isinstance(ev, (list, np.ndarray)):
                ev_arr = np.asarray(ev).ravel()
                base_value = float(ev_arr[1] if len(ev_arr) > 1 else ev_arr[0])
            else:
                base_value = float(ev)
            shap_method = "shap.TreeExplainer"
        elif model_name == "Logistic Regression":
            explainer = shap.LinearExplainer(model, bg_input)
            sv = explainer.shap_values(sample_input)
            shap_contributions = _extract_positive_class_shap(sv, len(FEATURE_NAMES)).tolist()
            ev = explainer.expected_value
            base_value = float(np.asarray(ev).ravel()[0])
            shap_method = "shap.LinearExplainer"
        else:
            # Support Vector Machine: KernelExplainer on small background summary
            bg_summary = bg_input[:25] if len(bg_input) > 25 else bg_input
            explainer = shap.KernelExplainer(lambda x: model.predict_proba(x)[:, 1], bg_summary)
            sv = explainer.shap_values(sample_input, nsamples=60, silent=True)
            shap_contributions = _extract_positive_class_shap(sv, len(FEATURE_NAMES)).tolist()
            base_value = float(np.asarray(explainer.expected_value).ravel()[0])
            shap_method = "shap.KernelExplainer"
    except Exception as exc:
        logger.warning("SHAP computation fallback for %s: %s", model_name, exc)
        # Transparent sensitivity fallback if SHAP raises
        shap_method = "feature_sensitivity_fallback"
        for idx, fname in enumerate(FEATURE_NAMES):
            val = feature_dict[fname]
            shap_contributions[idx] = round((-0.25 * val if fname == "missing_skill_ratio" else 0.25 * (val - 0.5)), 4)

    contributions: List[Dict[str, Any]] = []
    for idx, fname in enumerate(FEATURE_NAMES):
        s_val = round(float(shap_contributions[idx]), 4)
        contributions.append(
            {
                "feature": fname,
                "label": FEATURE_LABELS[fname],
                "value": round(float(feature_dict[fname]), 4),
                "shap_value": s_val,
                "impact": "positive" if s_val >= 0 else "negative",
            }
        )

    contributions_sorted = sorted(contributions, key=lambda x: abs(x["shap_value"]), reverse=True)
    positive_drivers = [c for c in contributions_sorted if c["shap_value"] > 0][:4]
    negative_drivers = [c for c in contributions_sorted if c["shap_value"] < 0][:4]

    reasons: List[str] = []
    if matched_skills:
        reasons.append(
            f"Candidate demonstrates {len(matched_skills)} required skill(s): {', '.join(matched_skills[:8])}."
        )
    if missing_skills:
        reasons.append(
            f"Missing {len(missing_skills)} required skill(s): {', '.join(missing_skills[:8])}."
        )
    if positive_drivers:
        top_pos = positive_drivers[0]
        reasons.append(
            f"Top positive ML driver: {top_pos['label']} (value={top_pos['value']}, SHAP=+{top_pos['shap_value']})."
        )
    if negative_drivers:
        top_neg = negative_drivers[0]
        reasons.append(
            f"Top limiting ML driver: {top_neg['label']} (value={top_neg['value']}, SHAP={top_neg['shap_value']})."
        )

    return {
        "model_explained": model_name,
        "shap_method": shap_method,
        "base_value": round(base_value, 4),
        "feature_contributions": contributions_sorted,
        "positive_contributions": positive_drivers,
        "negative_contributions": negative_drivers,
        "summary_reasons": reasons,
        "scope_disclaimer": (
            f"SHAP attributions explain the supervised {model_name} classifier over the 8 engineered matching features. "
            "SHAP does not inspect the internal transformer layers of pretrained Sentence-BERT."
        ),
        "prediction_label": model_prediction,
    }
