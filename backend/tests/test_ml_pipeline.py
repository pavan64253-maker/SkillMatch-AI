"""Dedicated unit tests for NLP preprocessing, skill extraction, feature engineering, and ML edge cases."""

import numpy as np
import pytest

from app.ml.feature_engineering import FEATURE_NAMES, build_feature_vector
from app.ml.model_predictor import ModelNotTrainedError, predict_compatibility
from app.ml.preprocessing import preprocess_text
from app.ml.skill_extractor import extract_skills
from app.ml.tfidf_matcher import compute_tfidf_similarity


def test_empty_inputs_handled_safely():
    assert preprocess_text("")["cleaned_text"] == ""
    assert extract_skills("") == []
    tfidf_res = compute_tfidf_similarity("", "")
    assert tfidf_res["similarity"] == 0.0


def test_skill_extraction_avoids_false_positives():
    skills = extract_skills("Built web applications with JavaScript, React, PostgreSQL, and Google Charts.")
    assert "JavaScript" in skills
    assert "React" in skills
    assert "PostgreSQL" in skills
    assert "Java" not in skills
    assert "Go" not in skills
    assert "R" not in skills


def test_unknown_and_missing_skills_feature_vector():
    built = build_feature_vector(
        tfidf_similarity=0.35,
        semantic_similarity=0.52,
        resume_skills=["UnknownProprietaryTool"],
        required_skills=["Python", "SQL"],
        preferred_skills=[],
        resume_years=None,
        job_min_years=3.0,
        resume_text="Experience with UnknownProprietaryTool",
        job_description="Requires Python and SQL",
    )
    assert built["skill_metrics"]["required_skill_match_ratio"] == 0.0
    assert built["skill_metrics"]["missing_skill_ratio"] == 1.0
    assert built["feature_vector"].shape == (1, len(FEATURE_NAMES))


def test_invalid_feature_dimensions_rejected():
    bad_vec = np.zeros((1, 3))
    with pytest.raises(ValueError):
        predict_compatibility(bad_vec, {k: 0.0 for k in FEATURE_NAMES})


def test_missing_model_directory_raises_clear_error(monkeypatch, tmp_path):
    from app.core import config
    from app.ml import model_predictor

    settings = config.get_settings()
    monkeypatch.setattr(settings, "ML_MODELS_DIR", str(tmp_path / "nonexistent_models"))
    model_predictor.reload_ml_bundle()
    try:
        with pytest.raises(ModelNotTrainedError):
            model_predictor.load_ml_bundle()
    finally:
        monkeypatch.undo()
        model_predictor.reload_ml_bundle()
