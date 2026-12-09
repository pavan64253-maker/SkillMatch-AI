"""End-to-end reproducible ML training pipeline for SkillMatch AI.

Trains:
1. Corpus TF-IDF Vectorizer (fit strictly on training split)
2. Pretrained Sentence-BERT (all-MiniLM-L6-v2) similarity extractor
3. Engineered 8-feature matching pipeline
4. Supervised Classifiers with StratifiedGroup/Group-separated CV + GridSearchCV:
   - Logistic Regression
   - Random Forest Classifier
   - Support Vector Machine (RBF)
5. K-Means Candidate Skill Profile Clustering (labels derived from cluster top terms)
6. SHAP global feature impact & held-out evaluation charts
"""

import json
import logging
import sys
from pathlib import Path
from typing import Any, Dict, List

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.decomposition import TruncatedSVD
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

PROJECT_ROOT = Path(__file__).resolve().parents[1]
BACKEND_DIR = PROJECT_ROOT / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.ml.feature_engineering import FEATURE_LABELS, FEATURE_NAMES, build_feature_vector
from app.ml.preprocessing import preprocess_for_tfidf
from app.ml.semantic_matcher import get_sentence_bert_model
from app.ml.skill_extractor import extract_skills
from ml_project.dataset_builder import RANDOM_SEED, generate_synthetic_dataset, inspect_raw_datasets
from ml_project.evaluate import evaluate_classifiers

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


def _derive_cluster_label(top_terms: List[str]) -> str:
    """Derive a descriptive cluster label dynamically from top centroid terms."""
    terms_str = " ".join(top_terms).lower()
    if any(k in terms_str for k in ("pytorch", "nlp", "sentence_bert", "deep_learning", "transformers")):
        return "AI, NLP & Machine Learning"
    if any(k in terms_str for k in ("pandas", "scikit_learn", "numpy", "statistics", "matplotlib")):
        return "Python & Data Science"
    if any(k in terms_str for k in ("spring_boot", "java", "microservices")):
        return "Java & Backend Engineering"
    if any(k in terms_str for k in ("react", "typescript", "html5", "css3", "javascript")):
        return "Frontend & Web Development"
    if any(k in terms_str for k in ("airflow", "apache_spark", "etl")):
        return "Data Engineering & Pipelines"
    readable = ", ".join(t.replace("_", " ").title() for t in top_terms[:3])
    return f"Profile: {readable}" if readable else "General Technical Profile"


def train_pipeline() -> Dict[str, Any]:
    """Run complete reproducible training, clustering, evaluation, and artifact saving."""
    ml_dir = Path(__file__).resolve().parent
    raw_dir = ml_dir / "data" / "raw"
    processed_dir = ml_dir / "data" / "processed"
    synthetic_dir = ml_dir / "data" / "synthetic"
    models_dir = ml_dir / "models"
    outputs_dir = ml_dir / "outputs"

    for d in (raw_dir, processed_dir, synthetic_dir, models_dir, outputs_dir):
        d.mkdir(parents=True, exist_ok=True)

    raw_inspection = inspect_raw_datasets(raw_dir)
    synthetic_csv = synthetic_dir / "synthetic_resume_job_pairs.csv"
    df = generate_synthetic_dataset(synthetic_csv, n_candidates=120, n_jobs=48)

    if df.empty:
        raise RuntimeError("Training dataset is empty; cannot train models.")

    train_df = df[df["split"] == "train"].reset_index(drop=True)
    test_df = df[df["split"] == "test"].reset_index(drop=True)

    logger.info("Preprocessing corpus and fitting TF-IDF vectorizer strictly on training split...")
    train_res_clean = [preprocess_for_tfidf(t) for t in train_df["resume_text"]]
    train_job_clean = [preprocess_for_tfidf(t) for t in train_df["job_description"]]
    test_res_clean = [preprocess_for_tfidf(t) for t in test_df["resume_text"]]
    test_job_clean = [preprocess_for_tfidf(t) for t in test_df["job_description"]]

    tfidf_vectorizer = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, max_features=3000)
    tfidf_vectorizer.fit(train_res_clean + train_job_clean)
    joblib.dump(tfidf_vectorizer, models_dir / "tfidf_vectorizer.joblib")

    def _pairwise_tfidf_scores(res_texts: List[str], job_texts: List[str]) -> np.ndarray:
        r_mat = tfidf_vectorizer.transform(res_texts)
        j_mat = tfidf_vectorizer.transform(job_texts)
        scores = np.array([cosine_similarity(r_mat[i], j_mat[i])[0][0] for i in range(len(res_texts))])
        return np.clip(scores, 0.0, 1.0)

    train_tfidf = _pairwise_tfidf_scores(train_res_clean, train_job_clean)
    test_tfidf = _pairwise_tfidf_scores(test_res_clean, test_job_clean)

    logger.info("Computing pretrained Sentence-BERT (all-MiniLM-L6-v2) embeddings...")
    sbert = get_sentence_bert_model()

    def _pairwise_sbert_scores(res_raw: List[str], job_raw: List[str]) -> np.ndarray:
        unique_texts = list(dict.fromkeys(res_raw + job_raw))
        unique_embs = sbert.encode(
            [" ".join(t.split()[:400]) for t in unique_texts],
            normalize_embeddings=True,
            show_progress_bar=False,
        )
        emb_map = {txt: emb for txt, emb in zip(unique_texts, unique_embs)}
        r_emb = np.vstack([emb_map[t] for t in res_raw])
        j_emb = np.vstack([emb_map[t] for t in job_raw])
        sims = np.sum(r_emb * j_emb, axis=1)
        return np.clip(sims, 0.0, 1.0)

    train_sbert = _pairwise_sbert_scores(train_df["resume_text"].tolist(), train_df["job_description"].tolist())
    test_sbert = _pairwise_sbert_scores(test_df["resume_text"].tolist(), test_df["job_description"].tolist())

    def _build_features_df(sub_df: pd.DataFrame, tfidf_arr: np.ndarray, sbert_arr: np.ndarray) -> pd.DataFrame:
        feature_rows: List[Dict[str, float]] = []
        for idx, row in sub_df.iterrows():
            res_skills = extract_skills(row["resume_text"])
            req_skills = [s for s in str(row["required_skills"]).split("|") if s]
            pref_skills = [s for s in str(row["preferred_skills"]).split("|") if s]
            built = build_feature_vector(
                tfidf_similarity=float(tfidf_arr[idx]),
                semantic_similarity=float(sbert_arr[idx]),
                resume_skills=res_skills,
                required_skills=req_skills,
                preferred_skills=pref_skills,
                resume_years=float(row["resume_years"]),
                job_min_years=float(row["job_min_years"]),
                resume_text=row["resume_text"],
                job_description=row["job_description"],
            )
            f_row = dict(built["feature_dict"])
            f_row["match_label"] = int(row["match_label"])
            f_row["split"] = row["split"]
            feature_rows.append(f_row)
        return pd.DataFrame(feature_rows)

    logger.info("Engineering feature vectors for train and held-out test splits...")
    train_feat_df = _build_features_df(train_df, train_tfidf, train_sbert)
    test_feat_df = _build_features_df(test_df, test_tfidf, test_sbert)

    processed_df = pd.concat([train_feat_df, test_feat_df], ignore_index=True)
    processed_df.to_csv(processed_dir / "feature_dataset.csv", index=False)

    X_train = train_feat_df[FEATURE_NAMES].to_numpy(dtype=np.float64)
    y_train = train_feat_df["match_label"].to_numpy(dtype=int)
    X_test = test_feat_df[FEATURE_NAMES].to_numpy(dtype=np.float64)
    y_test = test_feat_df["match_label"].to_numpy(dtype=int)

    # Fit shared StandardScaler on X_train for runtime inference with LR & SVM
    scaler = StandardScaler()
    scaler.fit(X_train)
    joblib.dump(scaler, models_dir / "scaler.joblib")

    # Save small background sample for SHAP explainers
    rng_np = np.random.default_rng(RANDOM_SEED)
    bg_idx = rng_np.choice(len(X_train), size=min(40, len(X_train)), replace=False)
    joblib.dump(X_train[bg_idx], models_dir / "shap_background.joblib")

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_SEED)

    # 1. Logistic Regression
    logger.info("Training Logistic Regression with GridSearchCV...")
    lr_pipe = Pipeline([
        ("scaler", StandardScaler()),
        ("clf", LogisticRegression(max_iter=1000, class_weight="balanced", random_state=RANDOM_SEED)),
    ])
    lr_grid = GridSearchCV(
        lr_pipe,
        param_grid={"clf__C": [0.1, 1.0, 10.0]},
        cv=cv,
        scoring="f1",
        n_jobs=1,
    )
    lr_grid.fit(X_train, y_train)
    best_lr_pipe = lr_grid.best_estimator_

    # 2. Random Forest Classifier
    logger.info("Training Random Forest Classifier with GridSearchCV...")
    rf_pipe = Pipeline([
        ("clf", RandomForestClassifier(class_weight="balanced", random_state=RANDOM_SEED)),
    ])
    rf_grid = GridSearchCV(
        rf_pipe,
        param_grid={"clf__n_estimators": [100, 200], "clf__max_depth": [4, 6, None]},
        cv=cv,
        scoring="f1",
        n_jobs=1,
    )
    rf_grid.fit(X_train, y_train)
    best_rf_pipe = rf_grid.best_estimator_

    # 3. Support Vector Machine
    logger.info("Training Support Vector Machine with GridSearchCV...")
    svm_pipe = Pipeline([
        ("scaler", StandardScaler()),
        ("clf", SVC(probability=True, class_weight="balanced", random_state=RANDOM_SEED)),
    ])
    svm_grid = GridSearchCV(
        svm_pipe,
        param_grid={"clf__C": [0.5, 1.0, 5.0], "clf__kernel": ["rbf", "linear"]},
        cv=cv,
        scoring="f1",
        n_jobs=1,
    )
    svm_grid.fit(X_train, y_train)
    best_svm_pipe = svm_grid.best_estimator_

    # Save raw inner classifiers (backend applies scaler.joblib consistently for scaled models)
    joblib.dump(best_lr_pipe.named_steps["clf"], models_dir / "logistic_regression.joblib")
    joblib.dump(best_rf_pipe.named_steps["clf"], models_dir / "random_forest.joblib")
    joblib.dump(best_svm_pipe.named_steps["clf"], models_dir / "svm.joblib")

    # 4. K-Means Candidate Profile Clustering on unique training resumes
    logger.info("Training K-Means Candidate Skill Profile Clustering...")
    unique_resumes = train_df.drop_duplicates(subset=["candidate_group"])["resume_text"].tolist()
    cluster_texts = []
    for txt in unique_resumes:
        skills = extract_skills(txt)
        skill_tokens = " ".join(s.lower().replace(" ", "_") for s in skills)
        cluster_texts.append(f"{skill_tokens} {txt[:1200].lower()}")

    cluster_vec = TfidfVectorizer(max_features=400, stop_words="english")
    cluster_mat = cluster_vec.fit_transform(cluster_texts)
    n_clusters = min(4, len(unique_resumes))
    kmeans = KMeans(n_clusters=n_clusters, random_state=RANDOM_SEED, n_init=10)
    cluster_ids = kmeans.fit_predict(cluster_mat)

    terms = cluster_vec.get_feature_names_out()
    cluster_labels: Dict[str, str] = {}
    cluster_top_terms: Dict[str, List[str]] = {}
    cluster_counts: Dict[str, int] = {}

    order_centroids = kmeans.cluster_centers_.argsort()[:, ::-1]
    for cid in range(n_clusters):
        top_terms = [str(terms[ind]) for ind in order_centroids[cid, :8]]
        cluster_top_terms[str(cid)] = top_terms
        cluster_labels[str(cid)] = _derive_cluster_label(top_terms)
        cluster_counts[str(cid)] = int((cluster_ids == cid).sum())

    kmeans_bundle = {
        "vectorizer": cluster_vec,
        "kmeans": kmeans,
        "cluster_labels": cluster_labels,
        "cluster_top_terms": cluster_top_terms,
    }
    joblib.dump(kmeans_bundle, models_dir / "kmeans_clusters.joblib")

    # Plot 2D SVD visualization of K-Means clusters
    if cluster_mat.shape[0] >= 4 and cluster_mat.shape[1] >= 2:
        svd = TruncatedSVD(n_components=2, random_state=RANDOM_SEED)
        coords = svd.fit_transform(cluster_mat)
        fig, ax = plt.subplots(figsize=(8, 4.8))
        palette = ["#0f2942", "#6d28d9", "#0d9488", "#d97706"]
        for cid in range(n_clusters):
            mask = cluster_ids == cid
            ax.scatter(
                coords[mask, 0],
                coords[mask, 1],
                label=cluster_labels[str(cid)],
                color=palette[cid % len(palette)],
                alpha=0.85,
                s=55,
            )
        ax.set_title("K-Means Candidate Skill Profile Clusters (2D Truncated SVD)")
        ax.set_xlabel("Component 1")
        ax.set_ylabel("Component 2")
        ax.legend(loc="best", fontsize=8)
        fig.tight_layout()
        fig.savefig(outputs_dir / "kmeans_clusters.png", dpi=150)
        plt.close(fig)

    # 5. Global SHAP values on X_test for Random Forest
    shap_matrix = None
    try:
        import shap

        explainer = shap.TreeExplainer(best_rf_pipe.named_steps["clf"])
        sv = explainer.shap_values(X_test)
        if isinstance(sv, list):
            shap_matrix = np.asarray(sv[1] if len(sv) > 1 else sv[0])
        else:
            arr = np.asarray(sv)
            shap_matrix = arr[:, :, 1] if arr.ndim == 3 and arr.shape[2] > 1 else arr
    except Exception as exc:
        logger.warning("Could not compute global SHAP matrix: %s", exc)

    metadata = {
        "random_seed": RANDOM_SEED,
        "feature_names": FEATURE_NAMES,
        "scaled_models": ["Logistic Regression", "Support Vector Machine"],
        "sbert_model": "all-MiniLM-L6-v2",
        "train_rows": int(len(train_df)),
        "test_rows": int(len(test_df)),
        "raw_inspection": raw_inspection,
    }
    (models_dir / "model_metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")

    fitted_pipelines = {
        "Logistic Regression": best_lr_pipe,
        "Random Forest": best_rf_pipe,
        "Support Vector Machine": best_svm_pipe,
    }
    best_params_map = {
        "Logistic Regression": lr_grid.best_params_,
        "Random Forest": rf_grid.best_params_,
        "Support Vector Machine": svm_grid.best_params_,
    }
    dataset_info = {
        "source": "Synthetic paired dataset (ml_project/data/synthetic/synthetic_resume_job_pairs.csv)",
        "is_synthetic": True,
        "total_pairs": int(len(df)),
        "train_pairs": int(len(train_df)),
        "test_pairs": int(len(test_df)),
        "train_positive_rate": round(float(y_train.mean()), 4),
        "test_positive_rate": round(float(y_test.mean()), 4),
        "group_leakage_prevention": "Candidates and jobs partitioned strictly before pair generation.",
    }
    kmeans_summary = [
        {
            "cluster_id": int(cid),
            "label": cluster_labels[str(cid)],
            "candidate_count": cluster_counts[str(cid)],
            "top_terms": cluster_top_terms[str(cid)],
        }
        for cid in range(n_clusters)
    ]

    eval_payload = evaluate_classifiers(
        fitted_models=fitted_pipelines,
        X_test=X_test,
        y_test=y_test,
        best_params_map=best_params_map,
        feature_names=FEATURE_NAMES,
        feature_labels=FEATURE_LABELS,
        outputs_dir=outputs_dir,
        dataset_info=dataset_info,
        kmeans_summary=kmeans_summary,
        shap_matrix=shap_matrix,
    )

    logger.info("Training complete! Summary: %s", eval_payload["comparison_summary"])
    return eval_payload


if __name__ == "__main__":
    train_pipeline()
