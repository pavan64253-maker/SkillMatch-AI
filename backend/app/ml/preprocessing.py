"""NLP text preprocessing pipeline preserving technical terms while normalizing text."""

import logging
import re
from functools import lru_cache
from typing import Any, Dict, List, Set

import nltk
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer

logger = logging.getLogger(__name__)

# Technical terms that should not be split or mangled during tokenization
PROTECTED_TECH_TERMS = {
    "c++": "cplusplus",
    "c#": "csharp",
    ".net": "dotnet",
    "asp.net": "aspdotnet",
    "node.js": "nodejs",
    "react.js": "reactjs",
    "vue.js": "vuejs",
    "next.js": "nextjs",
    "express.js": "expressjs",
    "scikit-learn": "scikitlearn",
    "sentence-bert": "sentencebert",
    "tf-idf": "tfidf",
    "k-means": "kmeans",
    "rest api": "restapi",
    "ci/cd": "cicd",
}

FALLBACK_STOPWORDS: Set[str] = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "has", "he",
    "in", "is", "it", "its", "of", "on", "that", "the", "to", "was", "were",
    "will", "with", "this", "or", "we", "you", "your", "our", "they", "their",
}


@lru_cache(maxsize=1)
def _get_stopwords() -> Set[str]:
    try:
        nltk.data.find("corpora/stopwords")
        return set(stopwords.words("english"))
    except LookupError:
        return FALLBACK_STOPWORDS


@lru_cache(maxsize=1)
def _get_spacy_nlp():
    try:
        import spacy

        return spacy.load("en_core_web_sm", disable=["ner", "parser"])
    except Exception as exc:
        logger.info("spaCy model unavailable (%s); using NLTK lemmatizer fallback.", exc)
        return None


@lru_cache(maxsize=1)
def _get_lemmatizer():
    try:
        nltk.data.find("corpora/wordnet")
        return WordNetLemmatizer()
    except LookupError:
        return None


def normalize_special_tech_tokens(text: str) -> str:
    """Protect special punctuation in technical terms (e.g. C++, C#, Node.js) before regex cleaning."""
    normalized = text.lower()
    for raw, replacement in PROTECTED_TECH_TERMS.items():
        pattern = rf"(?<![a-z0-9]){re.escape(raw)}(?![a-z0-9])"
        normalized = re.sub(pattern, f" {replacement} ", normalized)
    return normalized


def preprocess_text(text: str) -> Dict[str, Any]:
    """Run full NLP preprocessing: normalization, tokenization, stopword removal, lemmatization, dedup."""
    if not text or not text.strip():
        return {
            "original_text": "",
            "cleaned_text": "",
            "tokens": [],
            "unique_tokens": [],
            "token_count": 0,
        }

    stop_words = _get_stopwords()
    protected = normalize_special_tech_tokens(text)
    cleaned = re.sub(r"http\S+|www\.\S+|\S+@\S+", " ", protected)
    cleaned = re.sub(r"[^a-z0-9\s]", " ", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()

    nlp = _get_spacy_nlp()
    lemmas: List[str] = []

    if nlp is not None:
        doc = nlp(cleaned[:100000])
        for token in doc:
            word = token.text.strip()
            if not word or word in stop_words or len(word) < 2:
                continue
            lemma = token.lemma_.strip().lower()
            if lemma and lemma != "-pron-" and lemma not in stop_words:
                lemmas.append(lemma)
    else:
        lemmatizer = _get_lemmatizer()
        for word in cleaned.split():
            if word in stop_words or len(word) < 2:
                continue
            lemma = lemmatizer.lemmatize(word) if lemmatizer is not None else word
            lemmas.append(lemma)

    seen = set()
    unique_tokens: List[str] = []
    for tok in lemmas:
        if tok not in seen:
            seen.add(tok)
            unique_tokens.append(tok)

    return {
        "original_text": text,
        "cleaned_text": " ".join(lemmas),
        "tokens": lemmas,
        "unique_tokens": unique_tokens,
        "token_count": len(lemmas),
    }


def preprocess_for_tfidf(text: str) -> str:
    """Return lemmatized, stopword-filtered string ready for TF-IDF vectorization."""
    return preprocess_text(text)["cleaned_text"]
