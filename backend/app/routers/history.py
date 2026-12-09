"""History and report download routes (PDF and CSV exports)."""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Response, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.analysis import Analysis
from app.models.job import Job
from app.models.resume import Resume
from app.models.user import User
from app.services.job_service import get_owned_job
from app.services.matching_service import get_owned_analysis
from app.services.report_service import generate_analyses_csv, generate_analysis_pdf_bytes
from app.services.resume_service import get_owned_resume

history_router = APIRouter(prefix="/history", tags=["History"])
reports_router = APIRouter(prefix="/reports", tags=["Reports"])


@history_router.get("/")
def list_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List analysis history records owned by the authenticated user."""
    rows = (
        db.query(Analysis, Resume, Job)
        .join(Resume, Analysis.resume_id == Resume.id)
        .join(Job, Analysis.job_id == Job.id)
        .filter(Analysis.user_id == current_user.id)
        .order_by(Analysis.created_at.desc())
        .all()
    )
    return [
        {
            "id": a.id,
            "analysis_id": a.id,
            "resume_id": r.id,
            "job_id": j.id,
            "job_title": j.job_title,
            "resume_filename": r.filename,
            "compatibility_score": float(a.compatibility_score),
            "model_prediction": a.model_prediction,
            "status": a.status,
            "created_at": a.created_at.isoformat() if a.created_at else None,
        }
        for a, r, j in rows
    ]


@reports_router.get("/analysis/{analysis_id}")
def download_analysis_pdf(
    analysis_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Download a PDF analysis report for an owned matching analysis."""
    analysis = get_owned_analysis(db, analysis_id, current_user.id)
    resume = get_owned_resume(db, analysis.resume_id, current_user.id)
    job = get_owned_job(db, analysis.job_id, current_user.id)

    pdf_bytes = generate_analysis_pdf_bytes(analysis, resume, job)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="skillmatch_analysis_{analysis_id}.pdf"'
        },
    )


@reports_router.get("/export-csv")
def export_analyses_csv(
    analysis_id: Optional[int] = None,
    job_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Export owned matching analysis records as a CSV download."""
    query = (
        db.query(Analysis, Resume, Job)
        .join(Resume, Analysis.resume_id == Resume.id)
        .join(Job, Analysis.job_id == Job.id)
        .filter(Analysis.user_id == current_user.id)
    )
    if analysis_id is not None:
        query = query.filter(Analysis.id == analysis_id)
    if job_id is not None:
        query = query.filter(Analysis.job_id == job_id)

    rows = query.order_by(Analysis.compatibility_score.desc()).all()
    if not rows:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No matching analysis records found to export.",
        )

    csv_text = generate_analyses_csv(rows)
    return StreamingResponse(
        iter([csv_text]),
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="skillmatch_analyses.csv"'},
    )
