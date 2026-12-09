"""Resume upload, listing, inspection, and deletion routes."""

from fastapi import APIRouter, Depends, File, UploadFile, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.schemas.resume_schema import ResumeListResponse, ResumeResponse
from app.services.resume_service import (
    delete_owned_resume,
    get_owned_resume,
    get_user_resumes,
    process_and_store_resume,
    to_resume_response,
)

router = APIRouter(prefix="/resumes", tags=["Resumes"])


@router.post("/upload", response_model=ResumeResponse, status_code=status.HTTP_201_CREATED)
async def upload_resume(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Upload a PDF or DOCX resume, extract text/skills/experience, and store it."""
    resume = await process_and_store_resume(db, current_user.id, file)
    return to_resume_response(resume)


@router.get("/", response_model=ResumeListResponse)
def list_resumes(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List resumes uploaded by the authenticated user."""
    resumes = get_user_resumes(db, current_user.id)
    items = [to_resume_response(r) for r in resumes]
    return ResumeListResponse(items=items, total=len(items))


@router.get("/{resume_id}", response_model=ResumeResponse)
def get_resume(
    resume_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve a single resume owned by the authenticated user."""
    resume = get_owned_resume(db, resume_id, current_user.id)
    return to_resume_response(resume)


@router.delete("/{resume_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_resume(
    resume_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete a resume owned by the authenticated user."""
    delete_owned_resume(db, resume_id, current_user.id)
    return None
