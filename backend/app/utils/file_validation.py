"""File validation and safe storage utilities for uploaded resumes."""

import re
import uuid
from pathlib import Path
from typing import Tuple

from fastapi import HTTPException, UploadFile, status

from app.core.config import get_settings

ALLOWED_EXTENSIONS = {".pdf", ".docx"}
PDF_MAGIC = b"%PDF"
DOCX_MAGIC = b"PK\x03\x04"


def sanitize_filename(filename: str) -> str:
    """Strip directory paths and unsafe characters from an uploaded filename."""
    base = Path(filename or "resume").name
    cleaned = re.sub(r"[^A-Za-z0-9._-]", "_", base)
    return cleaned[:180] or "resume"


async def validate_and_read_resume(file: UploadFile) -> Tuple[str, str, bytes]:
    """Validate uploaded file extension, size, and magic header; return (safe_name, ext, content)."""
    settings = get_settings()
    if not file or not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No resume file was provided.",
        )

    safe_name = sanitize_filename(file.filename)
    ext = Path(safe_name).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file type '{ext}'. Only PDF and DOCX resumes are allowed.",
        )

    content = await file.read()
    if not content:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The uploaded file is empty.",
        )

    if len(content) > settings.max_upload_size_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds maximum allowed size of {settings.MAX_UPLOAD_SIZE_MB} MB.",
        )

    if ext == ".pdf" and not content.lstrip().startswith(PDF_MAGIC):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The uploaded file does not appear to be a valid PDF document.",
        )

    if ext == ".docx" and not content.startswith(DOCX_MAGIC):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The uploaded file does not appear to be a valid DOCX document.",
        )

    return safe_name, ext, content


def save_uploaded_bytes(user_id: int, safe_name: str, content: bytes) -> str:
    """Persist uploaded resume bytes inside a user-scoped upload directory."""
    settings = get_settings()
    user_dir = settings.upload_path / f"user_{user_id}"
    user_dir.mkdir(parents=True, exist_ok=True)
    unique_name = f"{uuid.uuid4().hex[:12]}_{safe_name}"
    target = user_dir / unique_name
    target.write_bytes(content)
    return str(target)
