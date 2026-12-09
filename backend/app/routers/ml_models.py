"""Machine learning model comparison, evaluation metrics, feature importance, and chart endpoints."""

from pathlib import Path
from typing import Any, Dict

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db
from app.core.security import get_current_user
from app.ml.model_evaluation import load_evaluation_artifacts
from app.ml.model_predictor import MODEL_FILE_MAP
from app.models.analysis import MLModelResult
from app.models.user import User

router = APIRouter(prefix="/ml", tags=["Machine Learning"])

ALLOWED_CHARTS = {
    "model_comparison.png",
    "confusion_matrices.png",
    "feature_importance.png",
    "shap_summary.png",
    "kmeans_clusters.png",
}


def sync_evaluation_to_db(db: Session, eval_data: Dict[str, Any]) -> None:
    """Persist evaluation metrics from evaluation_results.json into ml_model_results if empty or stale."""
    models = eval_data.get("models") or []
    if not models:
        return
    existing_count = db.query(MLModelResult).count()
    if existing_count > 0:
        return
    dataset_note = (eval_data.get("dataset_info") or {}).get("source", "Synthetic paired dataset")
    for m in models:
        db.add(
            MLModelResult(
                model_name=m["model_name"],
                accuracy=m["accuracy"],
                precision_score=m["precision_score"],
                recall_score=m["recall_score"],
                f1_score=m["f1_score"],
                roc_auc=m.get("roc_auc"),
                confusion_matrix=m.get("confusion_matrix"),
                feature_importance=m.get("feature_importance"),
                best_params=m.get("best_params"),
                dataset_note=dataset_note[:255],
            )
        )
    db.commit()


@router.get("/models")
def list_available_models(current_user: User = Depends(get_current_user)) -> Dict[str, Any]:
    """List supported supervised ML models and whether their trained artifacts exist on disk."""
    models_dir = get_settings().ml_models_path
    items = []
    for name, fname in MODEL_FILE_MAP.items():
        path = models_dir / fname
        items.append(
            {
                "name": name,
                "artifact_file": fname,
                "trained": path.exists(),
            }
        )
    return {
        "models": items,
        "sentence_bert_model": get_settings().SENTENCE_BERT_MODEL,
        "kmeans_trained": (models_dir / "kmeans_clusters.joblib").exists(),
    }


@router.get("/evaluation")
def get_ml_evaluation(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Dict[str, Any]:
    """Return actual held-out evaluation results from the training pipeline."""
    data = load_evaluation_artifacts()
    if data.get("available"):
        sync_evaluation_to_db(db, data)
    return data


@router.get("/comparison")
def get_ml_comparison(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Dict[str, Any]:
    """Return side-by-side comparison of Logistic Regression, Random Forest, and SVM."""
    data = load_evaluation_artifacts()
    if not data.get("available"):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Model evaluation metrics have not been generated yet. Run ml_project/train.py.",
        )
    sync_evaluation_to_db(db, data)
    return {
        "best_model": data.get("best_model"),
        "comparison_summary": data.get("comparison_summary"),
        "models": data.get("models", []),
        "dataset_info": data.get("dataset_info", {}),
        "kmeans_clusters": data.get("kmeans_clusters", []),
        "charts": data.get("charts", []),
        "synthetic_disclaimer": data.get("synthetic_disclaimer"),
    }


@router.get("/feature-importance")
def get_feature_importance(current_user: User = Depends(get_current_user)) -> Dict[str, Any]:
    """Return feature importance rankings for trained models."""
    data = load_evaluation_artifacts()
    if not data.get("available"):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Feature importance data is unavailable until models are trained.",
        )
    importance_by_model = {
        m["model_name"]: m.get("feature_importance", [])
        for m in data.get("models", [])
    }
    return {"feature_importance": importance_by_model}


@router.get("/charts/{chart_name}")
def get_evaluation_chart(chart_name: str):
    """Serve generated Matplotlib/Seaborn evaluation PNG charts safely."""
    if chart_name not in ALLOWED_CHARTS:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chart not found.")
    chart_path: Path = get_settings().ml_outputs_path / chart_name
    if not chart_path.exists():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chart file not generated yet.")
    return FileResponse(path=str(chart_path), media_type="image/png")
