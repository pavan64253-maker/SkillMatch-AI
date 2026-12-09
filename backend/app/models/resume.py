"""SQLAlchemy ORM model for uploaded resumes and parsed metadata."""

from sqlalchemy import JSON, Column, DateTime, ForeignKey, Integer, Numeric, String, Text, func
from sqlalchemy.orm import relationship

from app.core.database import Base


class Resume(Base):
    __tablename__ = "resumes"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    filename = Column(String(255), nullable=False)
    file_size_bytes = Column(Integer, nullable=False, default=0)
    stored_path = Column(String(512), nullable=True)
    candidate_name = Column(String(150), nullable=True)
    extracted_text = Column(Text, nullable=False)
    extracted_skills = Column(JSON, nullable=False, default=list)
    education = Column(JSON, nullable=True)
    experience = Column(JSON, nullable=True)
    experience_years = Column(Numeric(5, 2), nullable=True)
    cluster_id = Column(Integer, nullable=True)
    cluster_label = Column(String(120), nullable=True)
    created_at = Column(DateTime, nullable=False, server_default=func.now())

    owner = relationship("User", back_populates="resumes")
    analyses = relationship("Analysis", back_populates="resume", cascade="all, delete-orphan")
