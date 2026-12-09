"""Pydantic schemas for resume-to-job matching analysis, bulk ranking, and history."""

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field


class SingleAnalysisRequest(BaseModel):
    resume_id: Optional[int] = None
    job_id: Optional[int] = None
    job_title: Optional[str] = Field(None, min_length=2, max_length=200)
    job_description: Optional[str] = Field(None, min_length=20)
    required_skills: Optional[List[str]] = None
    preferred_skills: Optional[List[str]] = None
    experience_requirement: Optional[str] = None
    model_name: Optional[str] = "Random Forest"


class LearningTopicSuggestion(BaseModel):
    skill: str
    category: str
    recommended_topics: List[str]


class FeatureContribution(BaseModel):
    feature: str
    label: str
    value: float
    shap_value: float
    impact: str


class AnalysisDetailResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    resume_id: int
    job_id: int
    resume_filename: str
    candidate_name: Optional[str] = None
    job_title: str
    tfidf_score: float
    semantic_score: float
    skill_match_score: float
    compatibility_score: float
    model_prediction: str
    model_name: str
    model_confidence: Optional[float] = None
    matched_skills: List[str]
    missing_skills: List[str]
    additional_skills: List[str]
    preferred_matched_skills: List[str] = []
    preferred_missing_skills: List[str] = []
    required_skills: List[str] = []
    preferred_skills: List[str] = []
    resume_skills: List[str] = []
    explanation: Optional[Dict[str, Any]] = None
    experience_analysis: Optional[Dict[str, Any]] = None
    learning_recommendations: List[LearningTopicSuggestion] = []
    cluster_info: Optional[Dict[str, Any]] = None
    status: str
    created_at: datetime


class BulkCandidateResult(BaseModel):
    rank: int
    analysis_id: Optional[int] = None
    resume_id: Optional[int] = None
    filename: str
    candidate_name: Optional[str] = None
    compatibility_score: Optional[float] = None
    tfidf_score: Optional[float] = None
    semantic_score: Optional[float] = None
    skill_match_score: Optional[float] = None
    model_prediction: Optional[str] = None
    matched_skills: List[str] = []
    missing_skills: List[str] = []
    status: str
    error: Optional[str] = None


class BulkAnalysisResponse(BaseModel):
    job_id: int
    job_title: str
    total_files: int
    processed_count: int
    failed_count: int
    results: List[BulkCandidateResult]


class AnalysisHistoryItem(BaseModel):
    id: int
    analysis_id: Optional[int] = None
    resume_id: Optional[int] = None
    job_id: Optional[int] = None
    job_title: Optional[str] = None
    resume_filename: Optional[str] = None
    compatibility_score: Optional[float] = None
    model_prediction: Optional[str] = None
    status: str
    action: str
    created_at: datetime
