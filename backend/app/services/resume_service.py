"""Resume upload, parsing, storage, and ownership-protected retrieval service."""

from typing import List, Optional

from fastapi import HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.ml.model_predictor import predict_resume_cluster
from app.ml.skill_extractor import categorize_skills, extract_skills
from app.models.resume import Resume
from app.schemas.resume_schema import ResumeResponse
from app.utils.file_validation import save_uploaded_bytes, validate_and_read_resume
from app.utils.text_extraction import (
    extract_candidate_name,
    extract_education,
    extract_experience_info,
    extract_resume_text,
)


def to_resume_response(resume: Resume) -> ResumeResponse:
    """Convert a Resume ORM instance into a rich API response."""
    skills = resume.extracted_skills or []
    return ResumeResponse(
        id=resume.id,
        user_id=resume.user_id,
        filename=resume.filename,
        file_size_bytes=resume.file_size_bytes,
        candidate_name=resume.candidate_name,
        extracted_text=resume.extracted_text,
        extracted_skills=skills,
        categorized_skills=categorize_skills(skills),
        education=resume.education or [],
        experience=resume.experience or {},
        experience_years=float(resume.experience_years) if resume.experience_years is not None else None,
        cluster_id=resume.cluster_id,
        cluster_label=resume.cluster_label,
        created_at=resume.created_at,
    )


async def process_and_store_resume(db: Session, user_id: int, file: UploadFile) -> Resume:
    """Validate, extract text & NLP metadata, cluster, and persist an uploaded resume."""
    safe_name, ext, content = await validate_and_read_resume(file)

    try:
        extracted_text = extract_resume_text(ext, content)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc

    stored_path = save_uploaded_bytes(user_id, safe_name, content)
    skills = extract_skills(extracted_text)
    candidate_name = extract_candidate_name(extracted_text)
    education = extract_education(extracted_text)
    exp_info = extract_experience_info(extracted_text)
    cluster_info = predict_resume_cluster(skills, extracted_text)

    resume = Resume(
        user_id=user_id,
        filename=safe_name,
        file_size_bytes=len(content),
        stored_path=stored_path,
        candidate_name=candidate_name,
        extracted_text=extracted_text,
        extracted_skills=skills,
        education=education,
        experience=exp_info,
        experience_years=exp_info.get("estimated_years"),
        cluster_id=cluster_info.get("cluster_id") if cluster_info else None,
        cluster_label=cluster_info.get("cluster_label") if cluster_info else None,
    )
    db.add(resume)
    db.commit()
    db.refresh(resume)
    return resume


def get_user_resumes(db: Session, user_id: int) -> List[Resume]:
    return db.query(Resume).filter(Resume.user_id == user_id).order_by(Resume.created_at.desc()).all()


def get_owned_resume(db: Session, resume_id: int, user_id: int) -> Resume:
    resume = db.query(Resume).filter(Resume.id == resume_id).first()
    if not resume:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resume not found.")
    if resume.user_id != user_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You do not have access to this resume.")
    return resume


def delete_owned_resume(db: Session, resume_id: int, user_id: int) -> None:
    resume = get_owned_resume(db, resume_id, user_id)
    db.delete(resume)
    db.commit()
