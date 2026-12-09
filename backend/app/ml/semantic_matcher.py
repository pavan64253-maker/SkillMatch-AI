"""Pretrained Sentence-BERT (all-MiniLM-L6-v2) semantic similarity matcher."""

import logging
from functools import lru_cache
from typing import Any, Dict, Optional

import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

from app.core.config import get_settings

logger = logging.getLogger(__name__)


@lru_cache(maxsize=1)
def get_sentence_bert_model():
    """Load and cache pretrained Sentence-BERT model (preferring local HuggingFace cache)."""
    from sentence_transformers import SentenceTransformer

    settings = get_settings()
    model_name = settings.SENTENCE_BERT_MODEL
    try:
        return SentenceTransformer(model_name, local_files_only=True)
    except Exception:
        logger.info("Local cache miss for %s; attempting download.", model_name)
        return SentenceTransformer(model_name)


def compute_semantic_similarity(resume_text: str, job_description: str) -> Dict[str, Any]:
    """Encode resume and job description with pretrained Sentence-BERT and compute cosine similarity."""
    if not resume_text or not resume_text.strip() or not job_description or not job_description.strip():
        return {
            "similarity": 0.0,
            "model_name": get_settings().SENTENCE_BERT_MODEL,
            "available": False,
            "note": "Semantic similarity requires non-empty resume and job description text.",
        }

    try:
        model = get_sentence_bert_model()
        # Truncate very long documents sensibly while keeping key resume/job sections
        res_snippet = " ".join(resume_text.split()[:600])
        job_snippet = " ".join(job_description.split()[:600])
        embeddings = model.encode([res_snippet, job_snippet], normalize_embeddings=True)
        sim = float(cosine_similarity([embeddings[0]], [embeddings[1]])[0][0])
        sim = float(np.clip(sim, 0.0, 1.0))
        return {
            "similarity": round(sim, 4),
            "model_name": get_settings().SENTENCE_BERT_MODEL,
            "available": True,
            "note": "Cosine similarity of pretrained Sentence-BERT (all-MiniLM-L6-v2) embeddings; not trained from scratch and not a probability.",
        }
    except Exception as exc:
        logger.warning("Sentence-BERT inference failed (%s).", exc)
        return {
            "similarity": 0.0,
            "model_name": get_settings().SENTENCE_BERT_MODEL,
            "available": False,
            "note": f"Sentence-BERT unavailable: {exc}",
        }


def encode_texts(texts: list[str]) -> Optional[np.ndarray]:
    """Batch-encode texts with Sentence-BERT for offline training or clustering."""
    if not texts:
        return None
    model = get_sentence_bert_model()
    return model.encode(texts, normalize_embeddings=True, show_progress_bar=False)
