"""Reproducible dataset builder for resume-to-job matching pairs (with explicit synthetic labeling)."""

import hashlib
import logging
import random
from pathlib import Path
from typing import Any, Dict, List, Tuple

import pandas as pd

logger = logging.getLogger(__name__)

RANDOM_SEED = 42

# Domain templates used to construct diverse, realistic resumes and job descriptions
# across distinct candidate and job pools to avoid data leakage.
DOMAIN_PROFILES: Dict[str, Dict[str, Any]] = {
    "python_data_science": {
        "titles": [
            "Data Scientist",
            "Junior Data Scientist",
            "Applied Data Analyst",
            "Quantitative ML Analyst",
        ],
        "core_skills": ["Python", "Pandas", "NumPy", "Scikit-learn", "SQL", "Statistics", "Matplotlib", "Seaborn"],
        "secondary_skills": ["Machine Learning", "Feature Engineering", "A/B Testing", "MySQL", "PostgreSQL", "Git", "Data Visualization"],
        "degrees": ["Master of Science in Data Science", "Bachelor of Technology in Computer Science", "B.Sc in Statistics"],
        "responsibilities": [
            "Analyze structured and unstructured datasets to uncover actionable business insights",
            "Build, validate, and monitor predictive machine learning models using Scikit-learn and Python",
            "Perform exploratory data analysis, statistical hypothesis testing, and A/B experiments",
            "Communicate analytical findings through Matplotlib, Seaborn, and executive dashboards",
        ],
    },
    "ai_machine_learning": {
        "titles": [
            "Machine Learning Engineer",
            "NLP & AI Engineer",
            "Applied AI Scientist",
            "Deep Learning Developer",
        ],
        "core_skills": ["Python", "Machine Learning", "Deep Learning", "NLP", "PyTorch", "Scikit-learn", "Transformers", "Sentence-BERT"],
        "secondary_skills": ["spaCy", "NLTK", "TF-IDF", "SHAP", "FastAPI", "Hugging Face", "Git", "Pytest"],
        "degrees": ["M.Tech in Artificial Intelligence", "M.S. in Machine Learning", "B.Tech in Computer Science"],
        "responsibilities": [
            "Design and train NLP pipelines including tokenization, TF-IDF, and transformer embeddings",
            "Deploy machine learning inference services with FastAPI and PyTorch",
            "Implement explainable AI diagnostics with SHAP and evaluate models with ROC-AUC and F1",
            "Optimize feature engineering and hyperparameter tuning across supervised classifiers",
        ],
    },
    "java_backend": {
        "titles": [
            "Java Backend Engineer",
            "Senior Java Developer",
            "Backend Microservices Engineer",
            "Enterprise Java Developer",
        ],
        "core_skills": ["Java", "Spring Boot", "SQL", "MySQL", "REST API", "Microservices", "Git"],
        "secondary_skills": ["PostgreSQL", "Redis", "Apache Kafka", "Unit Testing", "Linux", "Agile"],
        "degrees": ["B.E. in Computer Science", "Bachelor of Science in Software Engineering", "M.S. in Computer Engineering"],
        "responsibilities": [
            "Architect scalable backend REST APIs and microservices using Java and Spring Boot",
            "Design relational schemas, optimize SQL queries, and manage transactions in MySQL",
            "Integrate Redis caching and event-driven pipelines with Apache Kafka",
            "Write automated unit and integration tests in an Agile delivery environment",
        ],
    },
    "frontend_web": {
        "titles": [
            "Frontend React Developer",
            "UI Software Engineer",
            "Senior Frontend Engineer",
            "React & TypeScript Developer",
        ],
        "core_skills": ["JavaScript", "TypeScript", "React", "HTML5", "CSS3", "REST API", "Git"],
        "secondary_skills": ["Next.js", "Redux", "Tailwind CSS", "Axios", "Jest", "Agile", "Bootstrap"],
        "degrees": ["B.Sc in Computer Science", "Bachelor of Engineering in Information Technology", "Diploma in Web Engineering"],
        "responsibilities": [
            "Build responsive, accessible React single-page applications with modern HTML5 and CSS3",
            "Manage application state cleanly and integrate REST APIs via Axios",
            "Write reusable UI components in TypeScript and maintain high Jest test coverage",
            "Collaborate with designers and backend engineers in Agile sprints",
        ],
    },
    "fullstack_python_react": {
        "titles": [
            "Full Stack Engineer (Python & React)",
            "Full Stack Web Developer",
            "Software Engineer - FastAPI & React",
            "Product Engineer",
        ],
        "core_skills": ["Python", "FastAPI", "React", "JavaScript", "SQL", "MySQL", "REST API", "Git"],
        "secondary_skills": ["SQLAlchemy", "TypeScript", "HTML5", "CSS3", "Pytest", "Linux", "Agile"],
        "degrees": ["B.Tech in Information Technology", "B.S. in Computer Science", "M.S. in Software Engineering"],
        "responsibilities": [
            "Develop end-to-end web features spanning React interfaces and FastAPI backend services",
            "Design relational database tables in MySQL using SQLAlchemy ORM",
            "Implement JWT authentication, input validation, and automated Pytest API suites",
            "Collaborate across product and data teams to ship reliable software",
        ],
    },
    "data_engineering": {
        "titles": [
            "Data Engineer",
            "ETL Pipeline Developer",
            "Analytics Platform Engineer",
            "Big Data Engineer",
        ],
        "core_skills": ["Python", "SQL", "ETL", "Apache Spark", "Airflow", "PostgreSQL", "Linux"],
        "secondary_skills": ["MySQL", "Apache Kafka", "Pandas", "Git", "Bash", "Pytest"],
        "degrees": ["B.Tech in Computer Science", "M.S. in Data Engineering", "B.E. in Information Science"],
        "responsibilities": [
            "Build fault-tolerant ETL pipelines with Python, Apache Spark, and Airflow",
            "Model relational data warehouses in PostgreSQL and MySQL for analytics workloads",
            "Stream real-time events via Apache Kafka and monitor pipeline SLAs on Linux",
            "Maintain automated data quality checks and version-controlled pipeline code",
        ],
    },
}

FIRST_NAMES = [
    "Aarav", "Priya", "Liam", "Sofia", "Noah", "Ananya", "Ethan", "Maya",
    "Daniel", "Kavya", "Lucas", "Zara", "Rohan", "Elena", "Mateo", "Neha",
    "Owen", "Diya", "Caleb", "Ishaan", "Hannah", "Vikram", "Clara", "Arjun",
]
LAST_NAMES = [
    "Sharma", "Patel", "Chen", "Rodriguez", "Kim", "Nair", "Johnson", "Walker",
    "Gupta", "Martinez", "Verma", "Lee", "Singh", "Brown", "Das", "Clark",
]


def inspect_raw_datasets(raw_dir: Path) -> Dict[str, Any]:
    """Inspect any user-supplied raw CSV datasets without assuming column schemas."""
    summary: Dict[str, Any] = {"raw_files_found": []}
    if not raw_dir.exists():
        return summary

    for csv_path in sorted(raw_dir.glob("*.csv")):
        try:
            df = pd.read_csv(csv_path, nrows=100)
            summary["raw_files_found"].append(
                {
                    "filename": csv_path.name,
                    "columns": list(df.columns),
                    "sample_rows": len(df),
                    "missing_values_in_sample": {col: int(df[col].isna().sum()) for col in df.columns},
                }
            )
        except Exception as exc:
            logger.warning("Could not inspect %s: %s", csv_path, exc)
    return summary


def _make_resume_record(
    rng: random.Random,
    candidate_idx: int,
    domain_key: str,
    seniority_years: float,
    skill_coverage: float,
    noise_domain: str = "",
) -> Dict[str, Any]:
    profile = DOMAIN_PROFILES[domain_key]
    name = f"{rng.choice(FIRST_NAMES)} {rng.choice(LAST_NAMES)}"
    all_domain_skills = profile["core_skills"] + profile["secondary_skills"]
    k = max(3, int(round(len(all_domain_skills) * skill_coverage)))
    chosen_skills = rng.sample(all_domain_skills, min(k, len(all_domain_skills)))

    if noise_domain and noise_domain in DOMAIN_PROFILES:
        extra = rng.sample(DOMAIN_PROFILES[noise_domain]["core_skills"], 2)
        for s in extra:
            if s not in chosen_skills:
                chosen_skills.append(s)

    degree = rng.choice(profile["degrees"])
    title = rng.choice(profile["titles"])
    bullets = rng.sample(profile["responsibilities"], min(3, len(profile["responsibilities"])))
    start_year = max(2010, int(2025 - seniority_years))

    resume_text = (
        f"{name}\n"
        f"{title}\n\n"
        f"Summary:\n"
        f"Results-driven {title} with {seniority_years:.1f} years of experience building software and analytical systems.\n\n"
        f"Technical Skills:\n"
        f"{', '.join(chosen_skills)}\n\n"
        f"Experience:\n"
        f"{title} ({start_year} - Present)\n"
        + "\n".join(f"- {b}" for b in bullets)
        + f"\n\nEducation:\n{degree}\n"
    )

    return {
        "candidate_group": f"cand_{candidate_idx}",
        "candidate_name": name,
        "domain": domain_key,
        "resume_years": round(seniority_years, 1),
        "resume_skills": chosen_skills,
        "resume_text": resume_text,
    }


def _make_job_record(
    rng: random.Random,
    job_idx: int,
    domain_key: str,
    min_years: float,
) -> Dict[str, Any]:
    profile = DOMAIN_PROFILES[domain_key]
    title = rng.choice(profile["titles"])
    req_count = rng.randint(5, len(profile["core_skills"]))
    required = rng.sample(profile["core_skills"], req_count)
    pref_count = rng.randint(3, min(5, len(profile["secondary_skills"])))
    preferred = rng.sample(profile["secondary_skills"], pref_count)
    bullets = profile["responsibilities"]
    degree = rng.choice(profile["degrees"])

    job_text = (
        f"Job Title: {title}\n"
        f"Experience Required: {min_years:.0f}+ years of hands-on experience.\n"
        f"Education: {degree} or equivalent.\n\n"
        f"Required Skills:\n"
        f"{', '.join(required)}\n\n"
        f"Preferred Skills:\n"
        f"{', '.join(preferred)}\n\n"
        f"Responsibilities:\n"
        + "\n".join(f"- {b}" for b in bullets)
    )

    return {
        "job_group": f"job_{job_idx}",
        "job_title": title,
        "domain": domain_key,
        "job_min_years": round(min_years, 1),
        "required_skills": required,
        "preferred_skills": preferred,
        "job_description": job_text,
    }


def generate_synthetic_dataset(output_path: Path, n_candidates: int = 120, n_jobs: int = 48) -> pd.DataFrame:
    """Generate a leak-free, group-identifiable synthetic resume-job matching dataset.

    Each candidate and job has a unique group ID so train/test splitting keeps
    candidate groups separated and avoids data leakage.
    """
    rng = random.Random(RANDOM_SEED)
    domain_keys = list(DOMAIN_PROFILES.keys())

    candidates: List[Dict[str, Any]] = []
    for idx in range(n_candidates):
        d_key = domain_keys[idx % len(domain_keys)]
        years = rng.choice([1.0, 2.0, 3.0, 4.0, 5.0, 6.5, 8.0])
        cov = rng.uniform(0.45, 0.95)
        noise = rng.choice([k for k in domain_keys if k != d_key]) if idx % 3 == 0 else ""
        candidates.append(_make_resume_record(rng, idx, d_key, years, cov, noise))

    jobs: List[Dict[str, Any]] = []
    for idx in range(n_jobs):
        d_key = domain_keys[idx % len(domain_keys)]
        min_yrs = rng.choice([1.0, 2.0, 3.0, 5.0])
        jobs.append(_make_job_record(rng, idx, d_key, min_yrs))

    # Partition candidates and jobs cleanly into 75% train pool and 25% test pool
    # BEFORE pairing so there is ZERO overlap of candidates or jobs between train and test!
    cand_indices = list(range(len(candidates)))
    job_indices = list(range(len(jobs)))
    rng.shuffle(cand_indices)
    rng.shuffle(job_indices)

    split_c = int(0.75 * len(cand_indices))
    split_j = int(0.75 * len(job_indices))

    train_cands = [candidates[i] for i in cand_indices[:split_c]]
    test_cands = [candidates[i] for i in cand_indices[split_c:]]
    train_jobs = [jobs[i] for i in job_indices[:split_j]]
    test_jobs = [jobs[i] for i in job_indices[split_j:]]

    rows: List[Dict[str, Any]] = []

    def _pair_pool(c_pool: List[Dict[str, Any]], j_pool: List[Dict[str, Any]], split_name: str):
        for cand in c_pool:
            same_domain_jobs = [j for j in j_pool if j["domain"] == cand["domain"]]
            diff_domain_jobs = [j for j in j_pool if j["domain"] != cand["domain"]]

            chosen_jobs = []
            if same_domain_jobs:
                chosen_jobs.extend(rng.sample(same_domain_jobs, min(3, len(same_domain_jobs))))
            if diff_domain_jobs:
                chosen_jobs.extend(rng.sample(diff_domain_jobs, min(3, len(diff_domain_jobs))))

            for job in chosen_jobs:
                cand_set = {s.lower() for s in cand["resume_skills"]}
                req_set = {s.lower() for s in job["required_skills"]}
                pref_set = {s.lower() for s in job["preferred_skills"]}

                req_ratio = len(cand_set & req_set) / max(len(req_set), 1)
                pref_ratio = len(cand_set & pref_set) / max(len(pref_set), 1)
                exp_ok = 1.0 if cand["resume_years"] >= job["job_min_years"] else (cand["resume_years"] / max(job["job_min_years"], 1.0))
                domain_bonus = 0.15 if cand["domain"] == job["domain"] else 0.0

                # Transparent rule score + slight realistic label boundary variation
                rule_score = 0.55 * req_ratio + 0.15 * pref_ratio + 0.15 * min(exp_ok, 1.0) + domain_bonus
                label = 1 if rule_score >= 0.58 else 0

                pair_hash = hashlib.md5(f"{cand['candidate_group']}_{job['job_group']}".encode()).hexdigest()[:10]
                rows.append(
                    {
                        "pair_id": pair_hash,
                        "split": split_name,
                        "candidate_group": cand["candidate_group"],
                        "job_group": job["job_group"],
                        "candidate_domain": cand["domain"],
                        "job_domain": job["domain"],
                        "resume_text": cand["resume_text"],
                        "job_title": job["job_title"],
                        "job_description": job["job_description"],
                        "required_skills": "|".join(job["required_skills"]),
                        "preferred_skills": "|".join(job["preferred_skills"]),
                        "resume_years": cand["resume_years"],
                        "job_min_years": job["job_min_years"],
                        "rule_score": round(rule_score, 4),
                        "match_label": label,
                        "is_synthetic": True,
                    }
                )

    _pair_pool(train_cands, train_jobs, "train")
    _pair_pool(test_cands, test_jobs, "test")

    df = pd.DataFrame(rows)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)
    logger.info("Generated synthetic dataset at %s with %d rows (train=%d, test=%d)",
                output_path, len(df), (df["split"] == "train").sum(), (df["split"] == "test").sum())
    return df
