# Datasets Documentation

## Public Reference Dataset Sources
1. **Resume Dataset (Kaggle)**
   - URL: https://www.kaggle.com/datasets/snehaanbhawal/resume-dataset
   - Usage: Resume text structure inspection, domain category distribution, and skill vocabulary coverage.
2. **Jobs and Job Description Dataset (Kaggle)**
   - URL: https://www.kaggle.com/datasets/kshitizregmi/jobs-and-job-description
   - Usage: Job description formatting, required vs. preferred sections, and responsibility patterns.
3. **Hugging Face Datasets**
   - URL: https://huggingface.co/datasets
   - Usage: Pretrained Sentence-BERT (`sentence-transformers/all-MiniLM-L6-v2`) semantic representations.

## Important Transparency Note on Match Labels
Public resume and job description datasets generally **do not include verified ground-truth hiring or resume-to-job match labels**.

To train supervised classifiers (`Logistic Regression`, `Random Forest`, `Support Vector Machine`) without fabricating real-world hiring claims:
- `ml_project/dataset_builder.py` inspects any CSV files placed in `ml_project/data/raw/` if present, AND builds a documented, reproducible synthetic paired dataset in `ml_project/data/synthetic/synthetic_resume_job_pairs.csv`.
- Every synthetic pair is explicitly marked with `is_synthetic = True` and labeled using transparent, deterministic matching rules combining domain alignment, required skill coverage, experience alignment, and semantic/lexical overlap.
- All reported model evaluation metrics reflect performance on the held-out synthetic test split and **must not be interpreted as real-world hiring accuracy**.
