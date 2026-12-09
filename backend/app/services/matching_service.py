"""Core resume-to-job matching orchestration combining NLP, ML, clustering, and SHAP."""

import logging
from typing import Any, Dict, Optional

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.ml.explainability import compute_shap_explanation
from app.ml.feature_engineering import build_feature_vector
from app.ml.model_predictor import ModelNotTrainedError, predict_compatibility, predict_resume_cluster
from app.ml.semantic_matcher import compute_semantic_similarity
from app.ml.skill_extractor import get_learning_suggestions
from app.ml.tfidf_matcher import compute_tfidf_similarity
from app.models.analysis import Analysis, AnalysisHistory
from app.models.job import Job
from app.models.resume import Resume
from app.schemas.analysis_schema import AnalysisDetailResponse, LearningTopicSuggestion

logger = logging.getLogger(__name__)


def build_analysis_response(analysis: Analysis, resume: Resume, job: Job) -> AnalysisDetailResponse:
    """Format an Analysis ORM row with linked resume/job details and learning suggestions."""
    missing = analysis.missing_skills or []
    suggestions = [
        LearningTopicSuggestion(**item) for item in get_learning_suggestions(missing)
    ]
    cluster_info = None
    if resume.cluster_label:
        cluster_info = {
            "cluster_id": resume.cluster_id,
            "cluster_label": resume.cluster_label,
        }

    return AnalysisDetailResponse(
        id=analysis.id,
        user_id=analysis.user_id,
        resume_id=analysis.resume_id,
        job_id=analysis.job_id,
        resume_filename=resume.filename,
        candidate_name=resume.candidate_name,
        job_title=job.job_title,
        tfidf_score=float(analysis.tfidf_score),
        semantic_score=float(analysis.semantic_score),
        skill_match_score=float(analysis.skill_match_score),
        compatibility_score=float(analysis.compatibility_score),
        model_prediction=analysis.model_prediction,
        model_name=analysis.model_name,
        model_confidence=float(analysis.model_confidence) if analysis.model_confidence is not None else None,
        matched_skills=analysis.matched_skills or [],
        missing_skills=missing,
        additional_skills=analysis.additional_skills or [],
        preferred_matched_skills=analysis.preferred_matched_skills or [],
        preferred_missing_skills=analysis.preferred_missing_skills or [],
        required_skills=job.required_skills or [],
        preferred_skills=job.preferred_skills or [],
        resume_skills=resume.extracted_skills or [],
        explanation=analysis.explanation,
        experience_analysis=analysis.experience_analysis,
        learning_recommendations=suggestions,
        cluster_info=cluster_info,
        status=analysis.status,
        created_at=analysis.created_at,
    )


def run_matching_analysis(
    db: Session,
    user_id: int,
    resume: Resume,
    job: Job,
    requested_model: Optional[str] = "Random Forest",
    action_name: str = "single_analysis",
) -> Analysis:
    """Execute full NLP + ML + SHAP matching pipeline for one resume and one job, and persist."""
    if not resume.extracted_text or not resume.extracted_text.strip():
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Resume has no extracted text to analyze.",
        )
    if not job.description or not job.description.strip():
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Job description cannot be empty.",
        )

    tfidf_result = compute_tfidf_similarity(resume.extracted_text, job.description)
    semantic_result = compute_semantic_similarity(resume.extracted_text, job.description)

    resume_years = float(resume.experience_years) if resume.experience_years is not None else None
    job_min_years = float(job.min_experience_years) if job.min_experience_years is not None else None

    built = build_feature_vector(
        tfidf_similarity=tfidf_result["similarity"],
        semantic_similarity=semantic_result["similarity"],
        resume_skills=resume.extracted_skills or [],
        required_skills=job.required_skills or [],
        preferred_skills=job.preferred_skills or [],
        resume_years=resume_years,
        job_min_years=job_min_years,
        resume_text=resume.extracted_text,
        job_description=job.description,
    )

    try:
        prediction = predict_compatibility(
            feature_vector=built["feature_vector"],
            feature_dict=built["feature_dict"],
            requested_model=requested_model,
        )
    except ModelNotTrainedError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Invalid ML prediction input: {exc}",
        ) from exc

    skill_metrics = built["skill_metrics"]
    shap_explanation = compute_shap_explanation(
        model_name=prediction["model_name"],
        feature_vector=built["feature_vector"],
        feature_dict=built["feature_dict"],
        matched_skills=skill_metrics["matched_skills"],
        missing_skills=skill_metrics["missing_skills"],
        model_prediction=prediction["model_prediction"],
    )

    if resume.cluster_label is None:
        cluster = predict_resume_cluster(resume.extracted_skills or [], resume.extracted_text)
        if cluster:
            resume.cluster_id = cluster["cluster_id"]
            resume.cluster_label = cluster["cluster_label"]

    explanation_payload: Dict[str, Any] = {
        "shap": shap_explanation,
        "tfidf_details": tfidf_result,
        "semantic_details": semantic_result,
        "score_formula": prediction["score_formula"],
        "all_model_predictions": prediction["all_model_predictions"],
        "feature_values": built["feature_dict"],
    }

    analysis = Analysis(
        user_id=user_id,
        resume_id=resume.id,
        job_id=job.id,
        tfidf_score=tfidf_result["similarity"],
        semantic_score=semantic_result["similarity"],
        skill_match_score=skill_metrics["required_skill_match_ratio"],
        compatibility_score=prediction["compatibility_score"],
        model_prediction=prediction["model_prediction"],
        model_name=prediction["model_name"],
        model_confidence=prediction["model_confidence"],
        matched_skills=skill_metrics["matched_skills"],
        missing_skills=skill_metrics["missing_skills"],
        additional_skills=skill_metrics["additional_skills"],
        preferred_matched_skills=skill_metrics["preferred_matched_skills"],
        preferred_missing_skills=skill_metrics["preferred_missing_skills"],
        explanation=explanation_payload,
        experience_analysis=built["experience_analysis"],
        status="completed",
    )

    try:
        db.add(analysis)
        db.flush()
        history = AnalysisHistory(
            user_id=user_id,
            analysis_id=analysis.id,
            action=action_name,
            details=f"{resume.filename} matched against {job.job_title} ({prediction['compatibility_score']}%)",
        )
        db.add(history)
        db.commit()
        db.refresh(analysis)
    except Exception as exc:
        db.rollback()
        logger.exception("Failed to save analysis transaction: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to save analysis results to the database.",
        ) from exc

    return analysis


def get_owned_analysis(db: Session, analysis_id: int, user_id: int) -> Analysis:
    analysis = db.query(Analysis).filter(Analysis.id == analysis_id).first()
    if not analysis:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Analysis record not found.")
    if analysis.user_id != user_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You do not have access to this analysis.")
    return analysis
