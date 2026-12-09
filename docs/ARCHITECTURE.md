# SkillMatch AI — System Architecture & ML Design

## 1. High-Level Architecture

```
React Frontend (Vite, Axios, Recharts, Lucide)
        |
        | HTTP + JWT Bearer Token (/api/*)
        v
FastAPI Backend (Pydantic, SQLAlchemy, PyJWT, bcrypt)
   ├── Routers: auth, users, resumes, jobs, analysis, dashboard, history, reports, ml
   ├── Services: resume_service, job_service, matching_service, ranking_service, report_service
   └── ML Engine: preprocessing, skill_extractor, tfidf_matcher, semantic_matcher,
                  feature_engineering, model_predictor, explainability, model_evaluation
        |
        +──> MySQL 8+ / 9.x (`resume_job_matcher`)
        +──> Saved Artifacts (`ml_project/models/*.joblib`, `ml_project/outputs/*.png|json`)
```

## 2. Core NLP & Machine Learning Pipeline

1. **Document Parsing**:
   - PDF extraction via `PyMuPDF` (`fitz`), DOCX paragraphs and tables via `python-docx`.
   - Magic-byte and file-size validation (`backend/app/utils/file_validation.py`).
2. **Preprocessing (`app/ml/preprocessing.py`)**:
   - Protects technical tokens (`C++`, `C#`, `.NET`, `Node.js`, `Scikit-learn`, `Sentence-BERT`, `TF-IDF`).
   - Stop-word removal and lemmatization with `spaCy` / `NLTK` fallback.
3. **Skill Extraction (`app/ml/skill_extractor.py`)**:
   - Boundary-safe regex matching over a categorized technical skill catalog and alias table.
   - Prevents false-positive substring matches (e.g., `JavaScript` does not trigger `Java`; `PostgreSQL` does not trigger `Go` or `R`).
4. **Similarity & Feature Engineering (`app/ml/feature_engineering.py`)**:
   - 8 engineered matching features:
     - `tfidf_similarity` (corpus TF-IDF cosine similarity)
     - `semantic_similarity` (pretrained `all-MiniLM-L6-v2` Sentence-BERT cosine similarity)
     - `required_skill_match_ratio`
     - `missing_skill_ratio`
     - `preferred_skill_match_ratio`
     - `experience_relevance`
     - `education_relevance`
     - `skill_jaccard_similarity`
5. **Supervised ML & Clustering (`ml_project/train.py`)**:
   - Candidates and job descriptions are partitioned into disjoint train and test pools **before** pairing to prevent data leakage.
   - Trains `Logistic Regression`, `Random Forest`, and `Support Vector Machine` via 5-fold `StratifiedKFold` + `GridSearchCV`.
   - Groups candidate skill profiles via `KMeans` (`n_clusters=4`) with labels derived from cluster centroid terms.
6. **Explainable AI (`app/ml/explainability.py`)**:
   - Uses `shap.TreeExplainer` (Random Forest), `shap.LinearExplainer` (Logistic Regression), and `shap.KernelExplainer` (SVM) to compute local feature attributions.
   - Explicitly notes that SHAP explains the supervised ML classifier over the 8 engineered features and does not inspect Sentence-BERT's internal transformer layers.
