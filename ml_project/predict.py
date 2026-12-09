"""Standalone CLI prediction utility for SkillMatch AI."""

import argparse
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
BACKEND_DIR = PROJECT_ROOT / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.ml.explainability import compute_shap_explanation
from app.ml.feature_engineering import build_feature_vector
from app.ml.model_predictor import predict_compatibility, predict_resume_cluster
from app.ml.semantic_matcher import compute_semantic_similarity
from app.ml.skill_extractor import extract_job_details, extract_skills
from app.ml.tfidf_matcher import compute_tfidf_similarity
from app.utils.text_extraction import extract_experience_info


def run_prediction(resume_text: str, job_title: str, job_description: str, model_name: str = "Random Forest") -> dict:
    resume_skills = extract_skills(resume_text)
    exp_info = extract_experience_info(resume_text)
    job_details = extract_job_details(job_title, job_description)

    tfidf_res = compute_tfidf_similarity(resume_text, job_description)
    sbert_res = compute_semantic_similarity(resume_text, job_description)

    built = build_feature_vector(
        tfidf_similarity=tfidf_res["similarity"],
        semantic_similarity=sbert_res["similarity"],
        resume_skills=resume_skills,
        required_skills=job_details["required_skills"],
        preferred_skills=job_details["preferred_skills"],
        resume_years=exp_info["estimated_years"],
        job_min_years=job_details["min_experience_years"],
        resume_text=resume_text,
        job_description=job_description,
    )

    pred = predict_compatibility(
        feature_vector=built["feature_vector"],
        feature_dict=built["feature_dict"],
        requested_model=model_name,
    )
    shap_exp = compute_shap_explanation(
        model_name=pred["model_name"],
        feature_vector=built["feature_vector"],
        feature_dict=built["feature_dict"],
        matched_skills=built["skill_metrics"]["matched_skills"],
        missing_skills=built["skill_metrics"]["missing_skills"],
        model_prediction=pred["model_prediction"],
    )
    cluster = predict_resume_cluster(resume_skills, resume_text)

    return {
        "job_title": job_title,
        "compatibility_score": pred["compatibility_score"],
        "model_prediction": pred["model_prediction"],
        "model_name": pred["model_name"],
        "model_confidence": pred["model_confidence"],
        "tfidf_score": tfidf_res["similarity"],
        "semantic_score": sbert_res["similarity"],
        "matched_skills": built["skill_metrics"]["matched_skills"],
        "missing_skills": built["skill_metrics"]["missing_skills"],
        "additional_skills": built["skill_metrics"]["additional_skills"],
        "cluster": cluster,
        "explanation": shap_exp,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run resume-to-job prediction via CLI.")
    parser.add_argument("--model", default="Random Forest", help="Model name (Logistic Regression, Random Forest, Support Vector Machine)")
    args = parser.parse_args()

    sample_resume = (
        "Priya Sharma\nMachine Learning Engineer\n4 years of experience in Python, FastAPI, "
        "Scikit-learn, PyTorch, NLP, Sentence-BERT, SHAP, MySQL, and Git.\nEducation: M.Tech in AI."
    )
    sample_job = (
        "Required Skills: Python, Machine Learning, NLP, Scikit-learn, PyTorch, SQL.\n"
        "Preferred Skills: FastAPI, SHAP, Sentence-BERT.\nExperience: 3+ years."
    )
    result = run_prediction(sample_resume, "Machine Learning Engineer", sample_job, model_name=args.model)
    print(json.dumps(result, indent=2))
