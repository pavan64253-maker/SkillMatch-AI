"""TF-IDF Vectorizer and Cosine Similarity matcher."""

import logging
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Optional

import joblib
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.core.config import get_settings
from app.ml.preprocessing import preprocess_for_tfidf

logger = logging.getLogger(__name__)


@lru_cache(maxsize=1)
def _load_saved_vectorizer() -> Optional[TfidfVectorizer]:
    settings = get_settings()
    path: Path = settings.ml_models_path / "tfidf_vectorizer.joblib"
    if path.exists():
        try:
            return joblib.load(path)
        except Exception as exc:
            logger.warning("Failed to load saved TF-IDF vectorizer (%s); using pairwise fallback.", exc)
    return None


def reload_tfidf_vectorizer() -> None:
    """Clear cached TF-IDF vectorizer after model retraining."""
    _load_saved_vectorizer.cache_clear()


def compute_tfidf_similarity(resume_text: str, job_description: str) -> Dict[str, Any]:
    """Compute TF-IDF cosine similarity and top overlapping lexical terms."""
    clean_resume = preprocess_for_tfidf(resume_text)
    clean_job = preprocess_for_tfidf(job_description)

    if not clean_resume or not clean_job:
        return {
            "similarity": 0.0,
            "overlapping_terms": [],
            "mode": "empty_input",
            "note": "TF-IDF cosine similarity requires non-empty preprocessed resume and job text.",
        }

    saved_vec = _load_saved_vectorizer()
    mode = "trained_corpus_vectorizer"
    vectorizer = saved_vec

    if vectorizer is None:
        mode = "pairwise_tfidf"
        vectorizer = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, min_df=1)
        matrix = vectorizer.fit_transform([clean_resume, clean_job])
    else:
        matrix = vectorizer.transform([clean_resume, clean_job])

    sim = float(cosine_similarity(matrix[0:1], matrix[1:2])[0][0])
    sim = float(np.clip(sim, 0.0, 1.0))

    # Extract top overlapping weighted terms
    feature_names = vectorizer.get_feature_names_out()
    res_vec = matrix[0].toarray().ravel()
    job_vec = matrix[1].toarray().ravel()
    overlap_scores = res_vec * job_vec
    top_indices = np.argsort(overlap_scores)[::-1]
    overlapping_terms: List[str] = [
        str(feature_names[idx])
        for idx in top_indices[:12]
        if overlap_scores[idx] > 0
    ]

    return {
        "similarity": round(sim, 4),
        "overlapping_terms": overlapping_terms,
        "mode": mode,
        "note": "Cosine similarity measures lexical TF-IDF overlap (0 to 1) and is not a hiring probability.",
    }
