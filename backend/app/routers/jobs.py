"""Job description creation, listing, inspection, and deletion routes."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.schemas.job_schema import JobCreate, JobListResponse, JobResponse
from app.services.job_service import (
    create_job_record,
    delete_owned_job,
    get_owned_job,
    get_user_jobs,
)

router = APIRouter(prefix="/jobs", tags=["Jobs"])


@router.post("/", response_model=JobResponse, status_code=status.HTTP_201_CREATED)
def create_job(
    payload: JobCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a job description and extract required/preferred skills and experience."""
    job = create_job_record(db, current_user.id, payload)
    return JobResponse.model_validate(job)


@router.get("/", response_model=JobListResponse)
def list_jobs(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List job descriptions created by the authenticated user."""
    jobs = get_user_jobs(db, current_user.id)
    items = [JobResponse.model_validate(j) for j in jobs]
    return JobListResponse(items=items, total=len(items))


@router.get("/{job_id}", response_model=JobResponse)
def get_job(
    job_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve a single job description owned by the authenticated user."""
    job = get_owned_job(db, job_id, current_user.id)
    return JobResponse.model_validate(job)


@router.delete("/{job_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_job(
    job_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete a job description owned by the authenticated user."""
    delete_owned_job(db, job_id, current_user.id)
    return None
