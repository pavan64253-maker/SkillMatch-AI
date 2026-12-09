"""Model evaluation, Matplotlib/Seaborn visualization, and comparison reporting."""

import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

import matplotlib
matplotlib.use("Agg")  # Non-interactive backend for headless chart generation
import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)

logger = logging.getLogger(__name__)


def evaluate_classifiers(
    fitted_models: Dict[str, Any],
    X_test: np.ndarray,
    y_test: np.ndarray,
    best_params_map: Dict[str, Dict[str, Any]],
    feature_names: List[str],
    feature_labels: Dict[str, str],
    outputs_dir: Path,
    dataset_info: Dict[str, Any],
    kmeans_summary: Dict[str, Any],
    shap_matrix: np.ndarray = None,
) -> Dict[str, Any]:
    """Evaluate all trained classifiers on held-out test set and generate Matplotlib/Seaborn charts."""
    outputs_dir.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid", palette="deep")

    model_results: List[Dict[str, Any]] = []
    confusion_matrices: Dict[str, List[List[int]]] = {}

    for name, pipeline in fitted_models.items():
        y_pred = pipeline.predict(X_test)
        if hasattr(pipeline, "predict_proba"):
            y_prob = pipeline.predict_proba(X_test)[:, 1]
            roc = float(roc_auc_score(y_test, y_prob))
        elif hasattr(pipeline, "decision_function"):
            y_prob = pipeline.decision_function(X_test)
            roc = float(roc_auc_score(y_test, y_prob))
        else:
            roc = None

        cm = confusion_matrix(y_test, y_pred).tolist()
        confusion_matrices[name] = cm

        metrics = {
            "model_name": name,
            "accuracy": round(float(accuracy_score(y_test, y_pred)), 4),
            "precision_score": round(float(precision_score(y_test, y_pred, zero_division=0)), 4),
            "recall_score": round(float(recall_score(y_test, y_pred, zero_division=0)), 4),
            "f1_score": round(float(f1_score(y_test, y_pred, zero_division=0)), 4),
            "roc_auc": round(roc, 4) if roc is not None else None,
            "confusion_matrix": cm,
            "best_params": best_params_map.get(name, {}),
        }

        # Feature importance / coefficients
        clf = pipeline.named_steps.get("clf", pipeline)
        if hasattr(clf, "feature_importances_"):
            importances = clf.feature_importances_
            metrics["feature_importance"] = [
                {
                    "feature": fname,
                    "label": feature_labels.get(fname, fname),
                    "importance": round(float(val), 4),
                }
                for fname, val in sorted(zip(feature_names, importances), key=lambda x: x[1], reverse=True)
            ]
        elif hasattr(clf, "coef_"):
            coefs = np.abs(clf.coef_[0])
            total = float(coefs.sum()) or 1.0
            metrics["feature_importance"] = [
                {
                    "feature": fname,
                    "label": feature_labels.get(fname, fname),
                    "importance": round(float(val / total), 4),
                }
                for fname, val in sorted(zip(feature_names, coefs), key=lambda x: x[1], reverse=True)
            ]
        else:
            metrics["feature_importance"] = []

        model_results.append(metrics)

    # Identify best model by F1-score then ROC-AUC
    best_model = max(
        model_results,
        key=lambda m: (m["f1_score"], m["roc_auc"] or 0.0, m["accuracy"]),
    )

    comparison_summary = (
        f"On the held-out synthetic test split ({len(y_test)} pairs), {best_model['model_name']} achieved the highest "
        f"F1-score ({best_model['f1_score']:.4f}) with Accuracy={best_model['accuracy']:.4f}, "
        f"Precision={best_model['precision_score']:.4f}, Recall={best_model['recall_score']:.4f}"
        + (f", and ROC-AUC={best_model['roc_auc']:.4f}." if best_model["roc_auc"] is not None else ".")
    )

    # Chart 1: Model Metrics Comparison Bar Chart
    fig, ax = plt.subplots(figsize=(9, 4.8))
    metric_keys = ["accuracy", "precision_score", "recall_score", "f1_score", "roc_auc"]
    metric_labels = ["Accuracy", "Precision", "Recall", "F1-Score", "ROC-AUC"]
    x = np.arange(len(metric_labels))
    width = 0.24
    colors = ["#0f2942", "#6d28d9", "#0d9488"]

    for idx, res in enumerate(model_results):
        vals = [res[k] if res[k] is not None else 0.0 for k in metric_keys]
        ax.bar(x + (idx - 1) * width, vals, width, label=res["model_name"], color=colors[idx % len(colors)])

    ax.set_ylim(0, 1.12)
    ax.set_xticks(x)
    ax.set_xticklabels(metric_labels)
    ax.set_ylabel("Score")
    ax.set_title("Supervised ML Model Comparison (Held-Out Synthetic Test Set)")
    ax.legend(loc="lower right")
    fig.tight_layout()
    fig.savefig(outputs_dir / "model_comparison.png", dpi=150)
    plt.close(fig)

    # Chart 2: Confusion Matrices
    fig, axes = plt.subplots(1, len(model_results), figsize=(4.2 * len(model_results), 3.8))
    if len(model_results) == 1:
        axes = [axes]
    for ax, res in zip(axes, model_results):
        cm_arr = np.array(res["confusion_matrix"])
        sns.heatmap(
            cm_arr,
            annot=True,
            fmt="d",
            cmap="Blues",
            cbar=False,
            ax=ax,
            xticklabels=["Low Match", "Compatible"],
            yticklabels=["Low Match", "Compatible"],
        )
        ax.set_title(res["model_name"])
        ax.set_xlabel("Predicted")
        ax.set_ylabel("Actual")
    fig.tight_layout()
    fig.savefig(outputs_dir / "confusion_matrices.png", dpi=150)
    plt.close(fig)

    # Chart 3: Feature Importance (Random Forest or best tree/linear model)
    rf_entry = next((m for m in model_results if m["model_name"] == "Random Forest"), model_results[0])
    if rf_entry.get("feature_importance"):
        fi_data = rf_entry["feature_importance"][::-1]
        fig, ax = plt.subplots(figsize=(8.5, 4.5))
        ax.barh(
            [item["label"] for item in fi_data],
            [item["importance"] for item in fi_data],
            color="#0d9488",
        )
        ax.set_xlabel("Relative Importance")
        ax.set_title(f"{rf_entry['model_name']} — Feature Importance")
        fig.tight_layout()
        fig.savefig(outputs_dir / "feature_importance.png", dpi=150)
        plt.close(fig)

    # Chart 4: Mean |SHAP| Summary Plot
    if shap_matrix is not None and len(shap_matrix) > 0:
        mean_abs_shap = np.mean(np.abs(shap_matrix), axis=0)
        order = np.argsort(mean_abs_shap)
        fig, ax = plt.subplots(figsize=(8.5, 4.5))
        ax.barh(
            [feature_labels.get(feature_names[i], feature_names[i]) for i in order],
            mean_abs_shap[order],
            color="#6d28d9",
        )
        ax.set_xlabel("Mean |SHAP Value| (Impact on Match Prediction)")
        ax.set_title("Global SHAP Feature Impact (Random Forest)")
        fig.tight_layout()
        fig.savefig(outputs_dir / "shap_summary.png", dpi=150)
        plt.close(fig)

    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "best_model": best_model["model_name"],
        "comparison_summary": comparison_summary,
        "dataset_info": dataset_info,
        "models": model_results,
        "kmeans_clusters": kmeans_summary,
        "synthetic_disclaimer": (
            "Metrics are computed on a held-out split of synthetic labeled resume-job pairs "
            "with strict candidate/job group separation. They do not represent real-world hiring accuracy."
        ),
    }

    (outputs_dir / "evaluation_results.json").write_text(
        json.dumps(payload, indent=2),
        encoding="utf-8",
    )
    return payload
