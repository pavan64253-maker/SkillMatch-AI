"""Job description parsing, persistence, and ownership-protected retrieval service."""

from typing import List

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.ml.skill_extractor import extract_job_details
from app.models.job import Job
from app.schemas.job_schema import JobCreate


def create_job_record(db: Session, user_id: int, payload: JobCreate) -> Job:
    """Extract required/preferred skills and experience from a job description and store in DB."""
    details = extract_job_details(
        job_title=payload.job_title,
        description=payload.description,
        explicit_required=payload.required_skills,
        explicit_preferred=payload.preferred_skills,
        explicit_experience=payload.experience_requirement,
    )

    job = Job(
        user_id=user_id,
        job_title=payload.job_title,
        description=payload.description,
        required_skills=details["required_skills"],
        preferred_skills=details["preferred_skills"],
        experience_requirement=details["experience_requirement"],
        min_experience_years=details["min_experience_years"],
        responsibilities=details["responsibilities"],
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    return job


def get_user_jobs(db: Session, user_id: int) -> List[Job]:
    return db.query(Job).filter(Job.user_id == user_id).order_by(Job.created_at.desc()).all()


def get_owned_job(db: Session, job_id: int, user_id: int) -> Job:
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job description not found.")
    if job.user_id != user_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You do not have access to this job description.")
    return job


def delete_owned_job(db: Session, job_id: int, user_id: int) -> None:
    job = get_owned_job(db, job_id, user_id)
    db.delete(job)
    db.commit()
