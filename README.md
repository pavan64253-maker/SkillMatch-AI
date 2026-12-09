# SkillMatch AI — AI-Powered Resume-to-Job Skill Matcher Using NLP & Machine Learning

SkillMatch AI is a full-stack AI/ML recruitment assistance web application built with **React.js**, **FastAPI**, **MySQL**, **scikit-learn**, **Sentence-BERT (`all-MiniLM-L6-v2`)**, **K-Means**, and **SHAP**. It parses PDF/DOCX resumes, extracts structured skills and experience, computes lexical and semantic similarity against job descriptions, predicts job compatibility with trained supervised ML models, ranks multiple candidates objectively, identifies skill gaps with targeted learning topics, and explains predictions using SHAP.

---

## Real-World Problem Statement

Recruiters frequently review dozens or hundreds of resumes per role, while candidates struggle to understand why their applications are filtered out or which technical skills they are missing. Simple keyword search misses semantically related experience, while opaque black-box scoring fails to explain why a candidate matched or did not match. SkillMatch AI addresses both problems by combining document parsing, NLP skill extraction, pretrained Sentence-BERT semantic similarity, supervised ML classification, and local SHAP explanations in an auditable workflow.

---

## Key Features

- **Landing Page & Authentication**: Responsive marketing landing page, candidate/recruiter registration, bcrypt password hashing, JWT bearer authentication, and profile management.
- **PDF & DOCX Resume Parsing**: Validates file magic bytes and extracts text, candidate names, education lines, and experience duration using **PyMuPDF** and **python-docx**.
- **Categorized NLP Skill Extraction**: Recognizes multi-word technical skills and aliases (`React.js` -> `React`, `sklearn` -> `Scikit-learn`, `sbert` -> `Sentence-BERT`) while guarding against substring false positives.
- **Dual Text Similarity**: Computes corpus **TF-IDF cosine similarity** alongside pretrained **Sentence-BERT (`all-MiniLM-L6-v2`)** semantic similarity—explicitly distinguishing similarity from probability.
- **Supervised ML Compatibility Prediction**: Evaluates 8 engineered features using **Logistic Regression**, **Random Forest**, and **Support Vector Machine (SVM)** trained via `GridSearchCV`.
- **Explainable AI (SHAP)**: Explains supervised ML predictions with per-feature positive and negative SHAP contributions.
- **Bulk Candidate Ranking**: Processes multiple resumes independently (fault-tolerant per file) and ranks candidates strictly by ML compatibility and skill overlap, with CSV export.
- **Skill Gap Analysis & Learning Topics**: Highlights matched, missing required, preferred, and additional skills with targeted technical learning topics.
- **ML Experiment Comparison Dashboard**: Displays held-out test metrics, confusion matrices, feature importance, K-Means candidate profile clusters, and Matplotlib/Seaborn visualizations.
- **PDF & CSV Report Exports**: Generates downloadable PDF reports (`ReportLab`) and CSV summaries.

---

## Technology Stack

| Layer | Technologies |
|---|---|
| **Frontend** | React 18, Vite, React Router DOM, Axios, Recharts, Lucide React, CSS3 |
| **Backend** | Python 3.10+, FastAPI, Pydantic v2, SQLAlchemy 2, Uvicorn, PyJWT, bcrypt, ReportLab |
| **Database** | MySQL (`resume_job_matcher`), PyMySQL / mysql-connector-python |
| **NLP & Deep Learning** | NLTK, spaCy, scikit-learn (`TfidfVectorizer`), Sentence-Transformers (`all-MiniLM-L6-v2`), PyTorch |
| **Machine Learning & XAI** | Logistic Regression, Random Forest, SVM, K-Means, SHAP, Joblib |
| **Document Processing & Charts** | PyMuPDF (`fitz`), python-docx, NumPy, Pandas, Matplotlib, Seaborn |
| **Testing** | Pytest, FastAPI TestClient, Vitest, React Testing Library |

---

## Project Folder Structure

```text
Resume_evaluationpro/
├── frontend/                   # React + Vite frontend (11 pages, services, AuthContext)
├── backend/                    # FastAPI modular backend (core, models, schemas, routers, services, ml, utils, tests)
├── ml_project/                 # Reproducible training, evaluation, CLI prediction, and 9 Jupyter notebooks
│   ├── data/                   # raw/, processed/, synthetic/
│   ├── models/                 # Trained .joblib classifiers, scaler, TF-IDF, K-Means, metadata
│   ├── notebooks/              # 01_eda.ipynb .. 09_explainable_ai.ipynb
│   └── outputs/                # evaluation_results.json and Matplotlib/Seaborn PNG plots
├── database/
│   └── schema.sql              # MySQL 8+/9.x initialization script
├── docs/
│   └── ARCHITECTURE.md
└── README.md
```

---

## Database Design (MySQL)

Database name: `resume_job_matcher` (defined in `database/schema.sql`)

- `users`: `id`, `full_name`, `email` (unique), `password_hash`, `role` (`candidate` / `recruiter`), timestamps
- `resumes`: `id`, `user_id` (FK), `filename`, `file_size_bytes`, `stored_path`, `candidate_name`, `extracted_text`, `extracted_skills` (JSON), `education` (JSON), `experience` (JSON), `experience_years`, `cluster_id`, `cluster_label`, `created_at`
- `jobs`: `id`, `user_id` (FK), `job_title`, `description`, `required_skills` (JSON), `preferred_skills` (JSON), `experience_requirement`, `min_experience_years`, `responsibilities` (JSON), `created_at`
- `analyses`: `id`, `user_id` (FK), `resume_id` (FK), `job_id` (FK), `tfidf_score`, `semantic_score`, `skill_match_score`, `compatibility_score`, `model_prediction`, `model_name`, `model_confidence`, `matched_skills` (JSON), `missing_skills` (JSON), `additional_skills` (JSON), `preferred_matched_skills` (JSON), `preferred_missing_skills` (JSON), `explanation` (JSON), `experience_analysis` (JSON), `status`, `created_at`
- `ml_model_results`: `id`, `model_name`, `accuracy`, `precision_score`, `recall_score`, `f1_score`, `roc_auc`, `confusion_matrix` (JSON), `feature_importance` (JSON), `best_params` (JSON), `dataset_note`, `trained_at`
- `analysis_history`: `id`, `user_id` (FK), `analysis_id` (FK), `action`, `details`, `created_at`

---

## Dataset Sources & Synthetic Labeling Transparency

Reference public datasets:
- Resume Dataset (Kaggle): https://www.kaggle.com/datasets/snehaanbhawal/resume-dataset
- Jobs and Job Description (Kaggle): https://www.kaggle.com/datasets/kshitizregmi/jobs-and-job-description
- Hugging Face Datasets: https://huggingface.co/datasets

Because public resume and job datasets do not include ground-truth hiring match labels, `ml_project/dataset_builder.py` generates a reproducible paired dataset (`ml_project/data/synthetic/synthetic_resume_job_pairs.csv`, 691 pairs: 540 train / 151 held-out test) with **strict candidate and job group separation** before pairing so there is zero data leakage across splits. All synthetic records are explicitly labeled `is_synthetic=True`.

---

## Actual ML Experiment Results (Held-Out Synthetic Test Split: 151 Pairs)

Generated by `python -m ml_project.train` and saved in `ml_project/outputs/evaluation_results.json`:

| Model | Accuracy | Precision | Recall | F1-Score | ROC-AUC | Best Params |
|---|---:|---:|---:|---:|---:|---|
| **Logistic Regression** | 0.9669 | 0.9672 | 0.9516 | 0.9593 | **0.9891** | `C=1.0` |
| **Random Forest** | 0.9536 | 0.9365 | 0.9516 | 0.9440 | 0.9880 | `max_depth=4, n_estimators=100` |
| **Support Vector Machine** | **0.9735** | **0.9677** | **0.9677** | **0.9677** | 0.9862 | `C=1.0, kernel='rbf'` |

**K-Means Candidate Profile Clusters (dynamically labeled from centroid terms):**
- Cluster 0: `Python & Data Science` (14 training profiles)
- Cluster 1: `Frontend & Web Development` (33 training profiles)
- Cluster 2: `Java & Backend Engineering` (27 training profiles)
- Cluster 3: `AI, NLP & Machine Learning` (16 training profiles)

> **Note:** These metrics reflect held-out evaluation on the synthetic paired dataset and do not represent real-world hiring accuracy.

---

## Windows Installation & Execution

### 1. MySQL Database Setup

Open MySQL CLI or MySQL Workbench and initialize the database:

```powershell
mysql -u root -p < database\schema.sql
```

### 2. Backend Setup (`backend/`)

```powershell
cd backend
python -m venv myenv --system-site-packages
.\myenv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Edit `backend\.env` and set your MySQL password (`DB_PASSWORD=...`) and a strong `SECRET_KEY`.

### 3. Train ML Models (from project root)

```powershell
.\backend\myenv\Scripts\python.exe -m ml_project.train
```

### 4. Start FastAPI Backend (from `backend/`)

```powershell
cd backend
.\myenv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

API interactive docs: `http://127.0.0.1:8000/docs`

### 5. Frontend Setup & Start (from `frontend/`)

```powershell
cd frontend
npm install
npm run dev
```

Frontend URL: `http://localhost:5173`

---

## API Endpoints Overview

- **Auth**: `POST /api/auth/register`, `POST /api/auth/login`, `GET /api/auth/me`
- **User**: `GET /api/users/profile`, `PUT /api/users/profile`
- **Resumes**: `POST /api/resumes/upload`, `GET /api/resumes/`, `GET /api/resumes/{resume_id}`, `DELETE /api/resumes/{resume_id}`
- **Jobs**: `POST /api/jobs/`, `GET /api/jobs/`, `GET /api/jobs/{job_id}`, `DELETE /api/jobs/{job_id}`
- **Analysis**: `POST /api/analysis/single`, `POST /api/analysis/bulk`, `GET /api/analysis/history`, `GET /api/analysis/{analysis_id}`, `DELETE /api/analysis/{analysis_id}`
- **Dashboard**: `GET /api/dashboard/summary`, `GET /api/dashboard/charts`
- **ML**: `GET /api/ml/models`, `GET /api/ml/evaluation`, `GET /api/ml/comparison`, `GET /api/ml/feature-importance`, `GET /api/ml/charts/{chart_name}`
- **Reports**: `GET /api/reports/analysis/{analysis_id}`, `GET /api/reports/export-csv`

---

## Limitations & Future Enhancements

- **Synthetic Training Labels**: Supervised classifiers are trained on rule-derived synthetic pairs due to the lack of public labeled hiring datasets; calibrating on verified recruiter feedback would improve real-world generalization.
- **Scanned PDFs**: PyMuPDF extracts selectable text; image-only scanned PDFs would require adding OCR (e.g., Tesseract).
- **Future Enhancements**: Multi-language resume support, feedback loop for recruiter calibration, and skill taxonomy expansion.
