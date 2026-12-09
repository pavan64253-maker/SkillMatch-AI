"""User dashboard summary and chart data endpoints backed exclusively by real DB records."""

from collections import Counter
from typing import Any, Dict, List

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.analysis import Analysis, AnalysisHistory
from app.models.job import Job
from app.models.resume import Resume
from app.models.user import User

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/summary")
def get_dashboard_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Dict[str, Any]:
    """Return real database counts, average matching score, recent analyses, and activity log."""
    total_resumes = db.query(func.count(Resume.id)).filter(Resume.user_id == current_user.id).scalar() or 0
    total_jobs = db.query(func.count(Job.id)).filter(Job.user_id == current_user.id).scalar() or 0
    total_analyses = db.query(func.count(Analysis.id)).filter(Analysis.user_id == current_user.id).scalar() or 0
    avg_score_raw = (
        db.query(func.avg(Analysis.compatibility_score))
        .filter(Analysis.user_id == current_user.id)
        .scalar()
    )
    average_score = round(float(avg_score_raw), 2) if avg_score_raw is not None else 0.0

    recent_rows = (
        db.query(Analysis, Resume, Job)
        .join(Resume, Analysis.resume_id == Resume.id)
        .join(Job, Analysis.job_id == Job.id)
        .filter(Analysis.user_id == current_user.id)
        .order_by(Analysis.created_at.desc())
        .limit(6)
        .all()
    )
    recent_analyses = [
        {
            "id": a.id,
            "resume_filename": r.filename,
            "candidate_name": r.candidate_name,
            "job_title": j.job_title,
            "compatibility_score": float(a.compatibility_score),
            "model_prediction": a.model_prediction,
            "created_at": a.created_at.isoformat() if a.created_at else None,
        }
        for a, r, j in recent_rows
    ]

    activity_rows = (
        db.query(AnalysisHistory)
        .filter(AnalysisHistory.user_id == current_user.id)
        .order_by(AnalysisHistory.created_at.desc())
        .limit(8)
        .all()
    )
    recent_activities = [
        {
            "id": act.id,
            "analysis_id": act.analysis_id,
            "action": act.action,
            "details": act.details,
            "created_at": act.created_at.isoformat() if act.created_at else None,
        }
        for act in activity_rows
    ]

    return {
        "total_resumes_analyzed": int(total_resumes),
        "total_jobs_analyzed": int(total_jobs),
        "total_analyses": int(total_analyses),
        "average_matching_score": average_score,
        "recent_analyses": recent_analyses,
        "recent_activities": recent_activities,
    }


@router.get("/charts")
def get_dashboard_charts(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Dict[str, Any]:
    """Return real score distribution buckets and top demanded job skills from DB records."""
    analyses = db.query(Analysis).filter(Analysis.user_id == current_user.id).all()
    jobs = db.query(Job).filter(Job.user_id == current_user.id).all()

    buckets = [
        {"range": "0-25%", "count": 0},
        {"range": "26-50%", "count": 0},
        {"range": "51-75%", "count": 0},
        {"range": "76-100%", "count": 0},
    ]
    for a in analyses:
        score = float(a.compatibility_score)
        if score <= 25:
            buckets[0]["count"] += 1
        elif score <= 50:
            buckets[1]["count"] += 1
        elif score <= 75:
            buckets[2]["count"] += 1
        else:
            buckets[3]["count"] += 1

    skill_counter: Counter = Counter()
    for job in jobs:
        for skill in (job.required_skills or []):
            skill_counter[skill] += 1

    skill_demand: List[Dict[str, Any]] = [
        {"skill": skill, "demand_count": count}
        for skill, count in skill_counter.most_common(10)
    ]

    return {
        "score_distribution": buckets,
        "skill_demand": skill_demand,
    }
