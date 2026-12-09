"""SQLAlchemy ORM models for matching analyses, ML model results, and history."""

from sqlalchemy import JSON, Column, DateTime, ForeignKey, Integer, Numeric, String, func
from sqlalchemy.orm import relationship

from app.core.database import Base


class Analysis(Base):
    __tablename__ = "analyses"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    resume_id = Column(Integer, ForeignKey("resumes.id", ondelete="CASCADE"), nullable=False, index=True)
    job_id = Column(Integer, ForeignKey("jobs.id", ondelete="CASCADE"), nullable=False, index=True)
    tfidf_score = Column(Numeric(6, 4), nullable=False)
    semantic_score = Column(Numeric(6, 4), nullable=False)
    skill_match_score = Column(Numeric(6, 4), nullable=False)
    compatibility_score = Column(Numeric(6, 2), nullable=False)
    model_prediction = Column(String(60), nullable=False)
    model_name = Column(String(80), nullable=False, default="Random Forest")
    model_confidence = Column(Numeric(6, 4), nullable=True)
    matched_skills = Column(JSON, nullable=False, default=list)
    missing_skills = Column(JSON, nullable=False, default=list)
    additional_skills = Column(JSON, nullable=False, default=list)
    preferred_matched_skills = Column(JSON, nullable=True)
    preferred_missing_skills = Column(JSON, nullable=True)
    explanation = Column(JSON, nullable=True)
    experience_analysis = Column(JSON, nullable=True)
    status = Column(String(40), nullable=False, default="completed")
    created_at = Column(DateTime, nullable=False, server_default=func.now())

    owner = relationship("User", back_populates="analyses")
    resume = relationship("Resume", back_populates="analyses")
    job = relationship("Job", back_populates="analyses")
    history_entries = relationship("AnalysisHistory", back_populates="analysis")


class MLModelResult(Base):
    __tablename__ = "ml_model_results"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    model_name = Column(String(100), nullable=False, index=True)
    accuracy = Column(Numeric(6, 4), nullable=False)
    precision_score = Column(Numeric(6, 4), nullable=False)
    recall_score = Column(Numeric(6, 4), nullable=False)
    f1_score = Column(Numeric(6, 4), nullable=False)
    roc_auc = Column(Numeric(6, 4), nullable=True)
    confusion_matrix = Column(JSON, nullable=True)
    feature_importance = Column(JSON, nullable=True)
    best_params = Column(JSON, nullable=True)
    dataset_note = Column(String(255), nullable=True)
    trained_at = Column(DateTime, nullable=False, server_default=func.now())


class AnalysisHistory(Base):
    __tablename__ = "analysis_history"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    analysis_id = Column(Integer, ForeignKey("analyses.id", ondelete="SET NULL"), nullable=True)
    action = Column(String(80), nullable=False)
    details = Column(String(255), nullable=True)
    created_at = Column(DateTime, nullable=False, server_default=func.now())

    owner = relationship("User", back_populates="history_logs")
    analysis = relationship("Analysis", back_populates="history_entries")
