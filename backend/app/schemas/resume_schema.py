"""Pydantic schemas for resume upload and parsed resume responses."""

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict


class ResumeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    filename: str
    file_size_bytes: int
    candidate_name: Optional[str] = None
    extracted_text: str
    extracted_skills: List[str]
    categorized_skills: Optional[Dict[str, List[str]]] = None
    education: Optional[List[str]] = None
    experience: Optional[Dict[str, Any]] = None
    experience_years: Optional[float] = None
    cluster_id: Optional[int] = None
    cluster_label: Optional[str] = None
    created_at: datetime


class ResumeListResponse(BaseModel):
    items: List[ResumeResponse]
    total: int
