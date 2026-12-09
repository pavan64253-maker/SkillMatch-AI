"""Pydantic schemas for job descriptions."""

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


class JobCreate(BaseModel):
    job_title: str = Field(..., min_length=2, max_length=200)
    description: str = Field(..., min_length=20)
    required_skills: Optional[List[str]] = None
    preferred_skills: Optional[List[str]] = None
    experience_requirement: Optional[str] = Field(None, max_length=120)

    @field_validator("job_title", "description")
    @classmethod
    def strip_text(cls, v: str) -> str:
        return v.strip()


class JobResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    job_title: str
    description: str
    required_skills: List[str]
    preferred_skills: List[str]
    experience_requirement: Optional[str] = None
    min_experience_years: Optional[float] = None
    responsibilities: Optional[List[str]] = None
    created_at: datetime


class JobListResponse(BaseModel):
    items: List[JobResponse]
    total: int
