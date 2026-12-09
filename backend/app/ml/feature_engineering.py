"""Feature engineering for supervised ML resume-to-job compatibility prediction."""

from typing import Any, Dict, List, Optional

import numpy as np

FEATURE_NAMES: List[str] = [
    "tfidf_similarity",
    "semantic_similarity",
    "required_skill_match_ratio",
    "missing_skill_ratio",
    "preferred_skill_match_ratio",
    "experience_relevance",
    "education_relevance",
    "skill_jaccard_similarity",
]

FEATURE_LABELS: Dict[str, str] = {
    "tfidf_similarity": "TF-IDF Cosine Similarity",
    "semantic_similarity": "Sentence-BERT Semantic Similarity",
    "required_skill_match_ratio": "Required Skill Match Ratio",
    "missing_skill_ratio": "Missing Required Skill Ratio",
    "preferred_skill_match_ratio": "Preferred Skill Match Ratio",
    "experience_relevance": "Experience Alignment Score",
    "education_relevance": "Education Alignment Score",
    "skill_jaccard_similarity": "Overall Skill Jaccard Overlap",
}

DEGREE_LEVELS = {
    "phd": 4,
    "ph.d": 4,
    "doctorate": 4,
    "master": 3,
    "m.tech": 3,
    "m.sc": 3,
    "m.s": 3,
    "mba": 3,
    "bachelor": 2,
    "b.tech": 2,
    "b.sc": 2,
    "b.e": 2,
    "b.s": 2,
    "diploma": 1,
    "associate": 1,
}


def _detect_degree_level(text: str) -> int:
    lower = (text or "").lower()
    best = 0
    for keyword, level in DEGREE_LEVELS.items():
        if keyword in lower:
            best = max(best, level)
    return best


def compute_experience_relevance(
    resume_years: Optional[float],
    job_min_years: Optional[float],
) -> Dict[str, Any]:
    """Compute experience alignment ratio safely without inventing missing years."""
    if job_min_years is None or job_min_years <= 0:
        return {
            "score": 0.5,
            "reliable": False,
            "resume_years": resume_years,
            "required_years": job_min_years,
            "summary": (
                f"Resume indicates ~{resume_years} yrs; job description did not specify a numeric year threshold."
                if resume_years is not None
                else "No explicit numeric experience requirement specified."
            ),
        }
    if resume_years is None:
        return {
            "score": 0.4,
            "reliable": False,
            "resume_years": None,
            "required_years": job_min_years,
            "summary": f"Job requires {job_min_years}+ yrs; numeric experience duration could not be reliably extracted from the resume.",
        }

    ratio = min(resume_years / max(job_min_years, 0.5), 1.2)
    score = round(min(max(ratio, 0.0), 1.0), 4)
    if resume_years >= job_min_years:
        summary = f"Meets requirement: ~{resume_years} yrs extracted vs {job_min_years}+ yrs required."
    else:
        summary = f"Below target: ~{resume_years} yrs extracted vs {job_min_years}+ yrs required."

    return {
        "score": score,
        "reliable": True,
        "resume_years": resume_years,
        "required_years": job_min_years,
        "summary": summary,
    }


def compute_education_relevance(resume_text: str, job_description: str) -> float:
    """Estimate education level alignment between resume and job description."""
    job_level = _detect_degree_level(job_description)
    resume_level = _detect_degree_level(resume_text)
    if job_level == 0:
        return 0.7 if resume_level >= 2 else 0.5
    if resume_level == 0:
        return 0.35
    if resume_level >= job_level:
        return 1.0
    return round(max(0.25, resume_level / job_level), 4)


def compute_skill_metrics(
    resume_skills: List[str],
    required_skills: List[str],
    preferred_skills: List[str],
) -> Dict[str, Any]:
    """Compute matched, missing, additional skills and skill overlap ratios."""
    res_map = {s.lower(): s for s in resume_skills if s.strip()}
    req_list = [s for s in required_skills if s.strip()]
    pref_list = [s for s in preferred_skills if s.strip()]

    matched_required = [s for s in req_list if s.lower() in res_map]
    missing_required = [s for s in req_list if s.lower() not in res_map]

    matched_preferred = [s for s in pref_list if s.lower() in res_map]
    missing_preferred = [s for s in pref_list if s.lower() not in res_map]

    req_and_pref_lower = {s.lower() for s in req_list + pref_list}
    additional_skills = [orig for low, orig in res_map.items() if low not in req_and_pref_lower]

    if req_list:
        req_ratio = len(matched_required) / len(req_list)
        missing_ratio = len(missing_required) / len(req_list)
    else:
        req_ratio = 0.0
        missing_ratio = 0.0

    if pref_list:
        pref_ratio = len(matched_preferred) / len(pref_list)
    else:
        pref_ratio = req_ratio  # Neutral alignment with required ratio when no preferred skills listed

    union_set = res_map.keys() | req_and_pref_lower
    inter_set = res_map.keys() & req_and_pref_lower
    jaccard = (len(inter_set) / len(union_set)) if union_set else 0.0

    return {
        "matched_skills": matched_required,
        "missing_skills": missing_required,
        "additional_skills": additional_skills,
        "preferred_matched_skills": matched_preferred,
        "preferred_missing_skills": missing_preferred,
        "required_skill_match_ratio": round(req_ratio, 4),
        "missing_skill_ratio": round(missing_ratio, 4),
        "preferred_skill_match_ratio": round(pref_ratio, 4),
        "skill_jaccard_similarity": round(jaccard, 4),
    }


def build_feature_vector(
    tfidf_similarity: float,
    semantic_similarity: float,
    resume_skills: List[str],
    required_skills: List[str],
    preferred_skills: List[str],
    resume_years: Optional[float],
    job_min_years: Optional[float],
    resume_text: str,
    job_description: str,
) -> Dict[str, Any]:
    """Assemble the exact ordered feature vector and diagnostic breakdown."""
    skill_metrics = compute_skill_metrics(resume_skills, required_skills, preferred_skills)
    exp_info = compute_experience_relevance(resume_years, job_min_years)
    edu_score = compute_education_relevance(resume_text, job_description)

    feature_dict = {
        "tfidf_similarity": round(float(np.clip(tfidf_similarity, 0.0, 1.0)), 4),
        "semantic_similarity": round(float(np.clip(semantic_similarity, 0.0, 1.0)), 4),
        "required_skill_match_ratio": skill_metrics["required_skill_match_ratio"],
        "missing_skill_ratio": skill_metrics["missing_skill_ratio"],
        "preferred_skill_match_ratio": skill_metrics["preferred_skill_match_ratio"],
        "experience_relevance": float(exp_info["score"]),
        "education_relevance": float(edu_score),
        "skill_jaccard_similarity": skill_metrics["skill_jaccard_similarity"],
    }

    vector = np.array([[feature_dict[name] for name in FEATURE_NAMES]], dtype=np.float64)

    return {
        "feature_dict": feature_dict,
        "feature_vector": vector,
        "skill_metrics": skill_metrics,
        "experience_analysis": exp_info,
        "education_relevance": edu_score,
    }
