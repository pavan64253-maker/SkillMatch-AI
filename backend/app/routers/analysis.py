"""Single analysis, bulk candidate ranking, and analysis retrieval routes."""

from typing import List, Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.analysis import Analysis
from app.models.job import Job
from app.models.resume import Resume
from app.models.user import User
from app.schemas.analysis_schema import (
    AnalysisDetailResponse,
    AnalysisHistoryItem,
    BulkAnalysisResponse,
    SingleAnalysisRequest,
)
from app.schemas.job_schema import JobCreate
from app.services.job_service import create_job_record, get_owned_job
from app.services.matching_service import (
    build_analysis_response,
    get_owned_analysis,
    run_matching_analysis,
)
from app.services.ranking_service import process_bulk_matching
from app.services.resume_service import get_owned_resume

router = APIRouter(prefix="/analysis", tags=["Analysis"])


def _parse_csv_skills(raw: Optional[str]) -> Optional[List[str]]:
    if not raw or not raw.strip():
        return None
    items = [part.strip() for part in raw.split(",") if part.strip()]
    return items or None


@router.post("/single", response_model=AnalysisDetailResponse, status_code=status.HTTP_201_CREATED)
def run_single_analysis(
    payload: SingleAnalysisRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Run NLP + ML matching analysis for one resume and one job description."""
    if not payload.resume_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="resume_id is required.",
        )

    resume = get_owned_resume(db, payload.resume_id, current_user.id)

    if payload.job_id:
        job = get_owned_job(db, payload.job_id, current_user.id)
    else:
        if not payload.job_title or not payload.job_description:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Provide either job_id or both job_title and job_description.",
            )
        job = create_job_record(
            db,
            current_user.id,
            JobCreate(
                job_title=payload.job_title,
                description=payload.job_description,
                required_skills=payload.required_skills,
                preferred_skills=payload.preferred_skills,
                experience_requirement=payload.experience_requirement,
            ),
        )

    analysis = run_matching_analysis(
        db=db,
        user_id=current_user.id,
        resume=resume,
        job=job,
        requested_model=payload.model_name or "Random Forest",
        action_name="single_analysis",
    )
    return build_analysis_response(analysis, resume, job)


@router.post("/bulk", response_model=BulkAnalysisResponse, status_code=status.HTTP_201_CREATED)
async def run_bulk_analysis(
    files: List[UploadFile] = File(...),
    job_id: Optional[int] = Form(None),
    job_title: Optional[str] = Form(None),
    job_description: Optional[str] = Form(None),
    required_skills: Optional[str] = Form(None),
    preferred_skills: Optional[str] = Form(None),
    experience_requirement: Optional[str] = Form(None),
    model_name: Optional[str] = Form("Random Forest"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Process multiple resumes independently against one job description and rank candidates."""
    if not files:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Upload at least one resume file for bulk analysis.",
        )

    if job_id is not None:
        job = get_owned_job(db, job_id, current_user.id)
    else:
        if not job_title or not job_title.strip() or not job_description or len(job_description.strip()) < 20:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Provide a valid job_title and job_description (at least 20 characters).",
            )
        job = create_job_record(
            db,
            current_user.id,
            JobCreate(
                job_title=job_title,
                description=job_description,
                required_skills=_parse_csv_skills(required_skills),
                preferred_skills=_parse_csv_skills(preferred_skills),
                experience_requirement=experience_requirement,
            ),
        )

    return await process_bulk_matching(
        db=db,
        user_id=current_user.id,
        files=files,
        job=job,
        requested_model=model_name or "Random Forest",
    )


@router.get("/history", response_model=List[AnalysisHistoryItem])
def get_analysis_history(
    search: Optional[str] = None,
    prediction_filter: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List analysis history records belonging exclusively to the authenticated user."""
    rows = (
        db.query(Analysis, Resume, Job)
        .join(Resume, Analysis.resume_id == Resume.id)
        .join(Job, Analysis.job_id == Job.id)
        .filter(Analysis.user_id == current_user.id)
        .order_by(Analysis.created_at.desc())
        .all()
    )

    items: List[AnalysisHistoryItem] = []
    search_low = search.strip().lower() if search else None
    pred_low = prediction_filter.strip().lower() if prediction_filter else None

    for analysis, resume, job in rows:
        if search_low:
            haystack = f"{job.job_title} {resume.filename} {resume.candidate_name or ''}".lower()
            if search_low not in haystack:
                continue
        if pred_low and pred_low != "all":
            if analysis.model_prediction.lower() != pred_low:
                continue

        items.append(
            AnalysisHistoryItem(
                id=analysis.id,
                analysis_id=analysis.id,
                resume_id=resume.id,
                job_id=job.id,
                job_title=job.job_title,
                resume_filename=resume.filename,
                compatibility_score=float(analysis.compatibility_score),
                model_prediction=analysis.model_prediction,
                status=analysis.status,
                action="matching_analysis",
                created_at=analysis.created_at,
            )
        )
    return items


@router.get("/{analysis_id}", response_model=AnalysisDetailResponse)
def get_analysis_detail(
    analysis_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve complete matching results and SHAP explanations for an owned analysis."""
    analysis = get_owned_analysis(db, analysis_id, current_user.id)
    resume = get_owned_resume(db, analysis.resume_id, current_user.id)
    job = get_owned_job(db, analysis.job_id, current_user.id)
    return build_analysis_response(analysis, resume, job)


@router.delete("/{analysis_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_analysis(
    analysis_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete an owned analysis record."""
    analysis = get_owned_analysis(db, analysis_id, current_user.id)
    db.delete(analysis)
    db.commit()
    return None
