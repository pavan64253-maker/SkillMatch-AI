"""Bulk resume processing and objective ML-based candidate ranking service."""

import logging
from typing import List, Optional

from fastapi import UploadFile
from sqlalchemy.orm import Session

from app.models.job import Job
from app.services.matching_service import run_matching_analysis
from app.services.resume_service import process_and_store_resume
from app.schemas.analysis_schema import BulkAnalysisResponse, BulkCandidateResult

logger = logging.getLogger(__name__)


async def process_bulk_matching(
    db: Session,
    user_id: int,
    files: List[UploadFile],
    job: Job,
    requested_model: Optional[str] = "Random Forest",
) -> BulkAnalysisResponse:
    """Process multiple uploaded resumes independently and rank candidates by ML compatibility score."""
    raw_results: List[BulkCandidateResult] = []
    processed_count = 0
    failed_count = 0

    for file in files:
        filename = (file.filename or "unknown_resume").strip()
        try:
            resume = await process_and_store_resume(db, user_id, file)
            analysis = run_matching_analysis(
                db=db,
                user_id=user_id,
                resume=resume,
                job=job,
                requested_model=requested_model,
                action_name="bulk_analysis",
            )
            processed_count += 1
            raw_results.append(
                BulkCandidateResult(
                    rank=0,
                    analysis_id=analysis.id,
                    resume_id=resume.id,
                    filename=resume.filename,
                    candidate_name=resume.candidate_name,
                    compatibility_score=float(analysis.compatibility_score),
                    tfidf_score=float(analysis.tfidf_score),
                    semantic_score=float(analysis.semantic_score),
                    skill_match_score=float(analysis.skill_match_score),
                    model_prediction=analysis.model_prediction,
                    matched_skills=analysis.matched_skills or [],
                    missing_skills=analysis.missing_skills or [],
                    status="completed",
                    error=None,
                )
            )
        except Exception as exc:
            failed_count += 1
            detail = getattr(exc, "detail", str(exc))
            logger.warning("Bulk file '%s' failed independently: %s", filename, detail)
            raw_results.append(
                BulkCandidateResult(
                    rank=0,
                    analysis_id=None,
                    resume_id=None,
                    filename=filename,
                    candidate_name=None,
                    compatibility_score=None,
                    tfidf_score=None,
                    semantic_score=None,
                    skill_match_score=None,
                    model_prediction="Failed",
                    matched_skills=[],
                    missing_skills=[],
                    status="failed",
                    error=str(detail),
                )
            )

    # Sort completed candidates descending by compatibility_score, then skill_match_score
    completed = sorted(
        [r for r in raw_results if r.status == "completed"],
        key=lambda x: (x.compatibility_score or 0.0, x.skill_match_score or 0.0),
        reverse=True,
    )
    failed = [r for r in raw_results if r.status != "completed"]

    ranked: List[BulkCandidateResult] = []
    for idx, item in enumerate(completed + failed, start=1):
        item.rank = idx
        ranked.append(item)

    return BulkAnalysisResponse(
        job_id=job.id,
        job_title=job.job_title,
        total_files=len(files),
        processed_count=processed_count,
        failed_count=failed_count,
        results=ranked,
    )
