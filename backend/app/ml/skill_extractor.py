"""Categorized technical skill dictionary, alias resolver, job parser, and learning suggestions."""

import re
from typing import Dict, List, Optional, Tuple

# Canonical skill -> (category, aliases)
SKILL_CATALOG: Dict[str, Tuple[str, List[str]]] = {
    # Programming Languages
    "Python": ("Programming Languages", ["python", "python3", "py"]),
    "Java": ("Programming Languages", ["java", "core java", "java ee", "jdk"]),
    "JavaScript": ("Programming Languages", ["javascript", "js", "ecmascript", "es6"]),
    "TypeScript": ("Programming Languages", ["typescript", "ts"]),
    "C++": ("Programming Languages", ["c++", "cpp"]),
    "C#": ("Programming Languages", ["c#", "csharp"]),
    "C": ("Programming Languages", ["c language", "c programming"]),
    "Go": ("Programming Languages", ["golang", "go programming", "go language"]),
    "Rust": ("Programming Languages", ["rust", "rustlang"]),
    "R": ("Programming Languages", ["r programming", "r language", "rstudio"]),
    "SQL": ("Programming Languages", ["sql", "t-sql", "pl/sql"]),
    "Scala": ("Programming Languages", ["scala"]),
    "PHP": ("Programming Languages", ["php"]),
    "Kotlin": ("Programming Languages", ["kotlin"]),
    "Swift": ("Programming Languages", ["swift"]),
    "Bash": ("Programming Languages", ["bash", "shell scripting", "shell script"]),

    # Frontend & Web
    "React": ("Frontend & Web", ["react", "react.js", "reactjs"]),
    "Angular": ("Frontend & Web", ["angular", "angularjs"]),
    "Vue.js": ("Frontend & Web", ["vue", "vue.js", "vuejs"]),
    "Next.js": ("Frontend & Web", ["next.js", "nextjs"]),
    "HTML5": ("Frontend & Web", ["html", "html5"]),
    "CSS3": ("Frontend & Web", ["css", "css3", "scss", "sass"]),
    "Tailwind CSS": ("Frontend & Web", ["tailwind", "tailwind css", "tailwindcss"]),
    "Bootstrap": ("Frontend & Web", ["bootstrap"]),
    "Redux": ("Frontend & Web", ["redux", "redux toolkit"]),
    "GraphQL": ("Frontend & Web", ["graphql"]),
    "REST API": ("Frontend & Web", ["rest", "rest api", "restful", "restful apis", "restful api"]),
    "Axios": ("Frontend & Web", ["axios"]),

    # Backend & Frameworks
    "FastAPI": ("Backend & Frameworks", ["fastapi"]),
    "Django": ("Backend & Frameworks", ["django", "django rest framework", "drf"]),
    "Flask": ("Backend & Frameworks", ["flask"]),
    "Spring Boot": ("Backend & Frameworks", ["spring boot", "spring framework", "spring"]),
    "Node.js": ("Backend & Frameworks", ["node.js", "nodejs", "node"]),
    "Express.js": ("Backend & Frameworks", ["express", "express.js", "expressjs"]),
    "ASP.NET": ("Backend & Frameworks", ["asp.net", ".net", "dotnet", ".net core"]),
    "Microservices": ("Backend & Frameworks", ["microservices", "microservice architecture"]),
    "WebSockets": ("Backend & Frameworks", ["websocket", "websockets"]),

    # Data Science & Machine Learning
    "Machine Learning": ("Data Science & ML", ["machine learning", "ml"]),
    "Deep Learning": ("Data Science & ML", ["deep learning", "dl"]),
    "NLP": ("Data Science & ML", ["nlp", "natural language processing"]),
    "Computer Vision": ("Data Science & ML", ["computer vision", "cv", "image processing"]),
    "Scikit-learn": ("Data Science & ML", ["scikit-learn", "sklearn", "scikit learn"]),
    "Pandas": ("Data Science & ML", ["pandas"]),
    "NumPy": ("Data Science & ML", ["numpy"]),
    "SciPy": ("Data Science & ML", ["scipy"]),
    "Matplotlib": ("Data Science & ML", ["matplotlib"]),
    "Seaborn": ("Data Science & ML", ["seaborn"]),
    "Feature Engineering": ("Data Science & ML", ["feature engineering", "feature selection"]),
    "XGBoost": ("Data Science & ML", ["xgboost"]),
    "LightGBM": ("Data Science & ML", ["lightgbm"]),
    "Statistics": ("Data Science & ML", ["statistics", "statistical analysis", "hypothesis testing"]),
    "A/B Testing": ("Data Science & ML", ["a/b testing", "ab testing"]),
    "Logistic Regression": ("Data Science & ML", ["logistic regression"]),
    "Random Forest": ("Data Science & ML", ["random forest", "random forests"]),
    "Support Vector Machine": ("Data Science & ML", ["support vector machine", "svm"]),
    "K-Means": ("Data Science & ML", ["k-means", "kmeans", "clustering"]),
    "TF-IDF": ("Data Science & ML", ["tf-idf", "tfidf"]),
    "SHAP": ("Data Science & ML", ["shap", "explainable ai", "xai"]),
    "Data Visualization": ("Data Science & ML", ["data visualization", "tableau", "power bi", "recharts"]),

    # Deep Learning & NLP Libraries
    "PyTorch": ("Deep Learning & AI", ["pytorch", "torch"]),
    "TensorFlow": ("Deep Learning & AI", ["tensorflow", "tf"]),
    "Keras": ("Deep Learning & AI", ["keras"]),
    "Transformers": ("Deep Learning & AI", ["transformers", "huggingface transformers"]),
    "Sentence-BERT": ("Deep Learning & AI", ["sentence-bert", "sbert", "sentence transformers", "all-minilm-l6-v2"]),
    "BERT": ("Deep Learning & AI", ["bert"]),
    "Hugging Face": ("Deep Learning & AI", ["hugging face", "huggingface"]),
    "spaCy": ("Deep Learning & AI", ["spacy"]),
    "NLTK": ("Deep Learning & AI", ["nltk"]),
    "OpenCV": ("Deep Learning & AI", ["opencv"]),

    # Databases & Data Engineering
    "MySQL": ("Databases & Data", ["mysql"]),
    "PostgreSQL": ("Databases & Data", ["postgresql", "postgres"]),
    "MongoDB": ("Databases & Data", ["mongodb", "mongo"]),
    "Redis": ("Databases & Data", ["redis"]),
    "SQLite": ("Databases & Data", ["sqlite"]),
    "SQLAlchemy": ("Databases & Data", ["sqlalchemy"]),
    "Elasticsearch": ("Databases & Data", ["elasticsearch"]),
    "Apache Spark": ("Databases & Data", ["apache spark", "pyspark", "spark"]),
    "Apache Kafka": ("Databases & Data", ["apache kafka", "kafka"]),
    "Airflow": ("Databases & Data", ["airflow", "apache airflow"]),
    "ETL": ("Databases & Data", ["etl", "data pipeline", "data pipelines"]),

    # DevOps, Tools & Testing
    "Git": ("Tools & Testing", ["git", "github", "gitlab"]),
    "Linux": ("Tools & Testing", ["linux", "ubuntu"]),
    "Pytest": ("Tools & Testing", ["pytest"]),
    "Jest": ("Tools & Testing", ["jest", "vitest"]),
    "Selenium": ("Tools & Testing", ["selenium"]),
    "Unit Testing": ("Tools & Testing", ["unit testing", "integration testing", "tdd"]),
    "Swagger": ("Tools & Testing", ["swagger", "openapi"]),
    "PyMuPDF": ("Tools & Testing", ["pymupdf", "fitz"]),

    # Methodologies & Soft Skills
    "Agile": ("Methodologies & Collaboration", ["agile", "scrum", "kanban"]),
    "Problem Solving": ("Methodologies & Collaboration", ["problem solving", "problem-solving"]),
    "Communication": ("Methodologies & Collaboration", ["communication", "stakeholder communication"]),
    "Leadership": ("Methodologies & Collaboration", ["leadership", "mentoring", "team lead"]),
    "Project Management": ("Methodologies & Collaboration", ["project management"]),
}

# Build fast alias lookup map
ALIAS_TO_CANONICAL: Dict[str, str] = {}
CANONICAL_TO_CATEGORY: Dict[str, str] = {}
for canonical, (category, aliases) in SKILL_CATALOG.items():
    CANONICAL_TO_CATEGORY[canonical] = category
    ALIAS_TO_CANONICAL[canonical.lower()] = canonical
    for alias in aliases:
        ALIAS_TO_CANONICAL[alias.lower()] = canonical

# Precompile safe boundary patterns for aliases (longest first to prefer specific multi-word skills)
_SORTED_ALIASES = sorted(ALIAS_TO_CANONICAL.keys(), key=len, reverse=True)
_ALIAS_PATTERNS: List[Tuple[str, str, re.Pattern]] = []
for _alias in _SORTED_ALIASES:
    _canonical = ALIAS_TO_CANONICAL[_alias]
    # Short ambiguous abbreviations need stricter boundaries; allow trailing sentence periods (e.g. "SQL.")
    if _alias in {"r", "c", "py", "js", "ts", "ml", "dl", "cv", "tf", "go"}:
        _pat = re.compile(rf"(?<![a-z0-9_+#/-]){re.escape(_alias)}(?![a-z0-9_+#/-]|(?:\.[a-z0-9]))")
    else:
        _pat = re.compile(rf"(?<![a-z0-9_+#])(?<!\.){re.escape(_alias)}(?![a-z0-9_+#]|(?:\.[a-z0-9]))")
    _ALIAS_PATTERNS.append((_alias, _canonical, _pat))

LEARNING_TOPICS: Dict[str, List[str]] = {
    "Python": ["Python data structures and OOP", "Writing clean modular Python packages", "Virtual environments and dependency management"],
    "FastAPI": ["Pydantic request/response validation", "Dependency injection and JWT authentication", "Async endpoints and OpenAPI docs"],
    "React": ["Functional components and hooks (useState, useEffect, useContext)", "Client-side routing with React Router", "API integration with Axios"],
    "SQL": ["Relational schema design and normalization", "Complex JOINs, GROUP BY, and indexing", "Query optimization and transactions"],
    "MySQL": ["Relational keys, constraints, and indexes", "JSON column usage in MySQL 8+", "Connection pooling with SQLAlchemy and PyMySQL"],
    "Machine Learning": ["Supervised classification vs regression workflows", "Train/test splitting and cross-validation", "Hyperparameter tuning with GridSearchCV"],
    "NLP": ["Tokenization, lemmatization, and stop-word handling", "TF-IDF vectorization and cosine similarity", "Named entity and skill extraction pipelines"],
    "Scikit-learn": ["Pipelines and StandardScaler preprocessing", "Logistic Regression, Random Forest, and SVM", "Classification metrics (Precision, Recall, F1, ROC-AUC)"],
    "PyTorch": ["Tensors, autograd, and neural network modules", "Pretrained model inference workflows", "Batch encoding and device management"],
    "Sentence-BERT": ["Dense sentence embeddings with all-MiniLM-L6-v2", "Semantic cosine similarity scoring", "Comparing lexical TF-IDF vs dense embeddings"],
    "SHAP": ["Local feature attribution for tree and linear models", "Interpreting positive vs negative feature contributions", "Explaining model predictions transparently"],
    "TypeScript": ["Static typing for React components and API payloads", "Interfaces, generics, and type narrowing"],
    "Java": ["Object-oriented design and Collections framework", "Spring Boot REST services and JPA"],
    "Spring Boot": ["Dependency injection and REST controllers", "Spring Data JPA and security configuration"],
    "Node.js": ["Asynchronous event loop and Express routing", "Middleware and REST API error handling"],
    "Pandas": ["DataFrame filtering, grouping, and merging", "Handling missing data and feature preparation"],
    "NumPy": ["Vectorized array operations and broadcasting", "Linear algebra helpers for ML features"],
    "Git": ["Branching, merging, and pull request workflows", "Resolving merge conflicts cleanly"],
    "Pytest": ["Fixtures, parametrized tests, and mocking", "API integration testing with FastAPI TestClient"],
}


def normalize_skill_name(skill: str) -> str:
    """Normalize a user-provided or extracted skill string to its canonical form when known."""
    cleaned = " ".join(skill.strip().split())
    if not cleaned:
        return ""
    return ALIAS_TO_CANONICAL.get(cleaned.lower(), cleaned)


def extract_skills(text: str) -> List[str]:
    """Extract canonical technical and domain skills from text without false-positive substring hits."""
    if not text or not text.strip():
        return []
    lowered = text.lower()
    # Prevent "c++" or "c#" from also matching "c"
    matched_set = set()
    ordered: List[str] = []

    for alias, canonical, pattern in _ALIAS_PATTERNS:
        if canonical in matched_set:
            continue
        if pattern.search(lowered):
            matched_set.add(canonical)
            ordered.append(canonical)

    # Guard against "Java" matching only because of "JavaScript"
    if "Java" in matched_set and "JavaScript" in matched_set:
        without_js = re.sub(r"\bjavascript\b", " ", lowered)
        if not re.search(r"(?<![a-z0-9_+#.])(?:java|core java|java ee|jdk)(?![a-z0-9_+#.])", without_js):
            matched_set.remove("Java")
            ordered = [s for s in ordered if s != "Java"]

    return ordered


def categorize_skills(skills: List[str]) -> Dict[str, List[str]]:
    """Group a list of skills into their skill categories."""
    grouped: Dict[str, List[str]] = {}
    for skill in skills:
        category = CANONICAL_TO_CATEGORY.get(skill, "Other Skills")
        grouped.setdefault(category, []).append(skill)
    return grouped


def extract_job_details(
    job_title: str,
    description: str,
    explicit_required: Optional[List[str]] = None,
    explicit_preferred: Optional[List[str]] = None,
    explicit_experience: Optional[str] = None,
) -> Dict[str, object]:
    """Parse a job description into required skills, preferred skills, experience requirement, and responsibilities."""
    all_desc_skills = extract_skills(f"{job_title}\n{description}")
    lines = [line.strip() for line in description.splitlines() if line.strip()]

    preferred_lines: List[str] = []
    required_lines: List[str] = []
    responsibilities: List[str] = []

    section = "general"
    for line in lines:
        low = line.lower()
        if any(k in low for k in ("preferred", "nice to have", "bonus", "good to have", "desirable")):
            section = "preferred"
            preferred_lines.append(line)
            continue
        if any(k in low for k in ("required", "must have", "requirements", "qualifications", "mandatory")):
            section = "required"
            required_lines.append(line)
            continue
        if any(k in low for k in ("responsibilit", "what you will do", "duties", "key tasks")):
            section = "responsibilities"
            continue

        if section == "preferred":
            preferred_lines.append(line)
        elif section == "required":
            required_lines.append(line)
        elif section == "responsibilities":
            cleaned_bullet = line.lstrip("-•*0123456789. ").strip()
            if len(cleaned_bullet) > 8:
                responsibilities.append(cleaned_bullet)

    inferred_preferred = extract_skills("\n".join(preferred_lines)) if preferred_lines else []
    inferred_required = extract_skills("\n".join(required_lines)) if required_lines else []

    if explicit_required:
        req_skills = []
        seen = set()
        for s in explicit_required:
            norm = normalize_skill_name(s)
            if norm and norm.lower() not in seen:
                seen.add(norm.lower())
                req_skills.append(norm)
    else:
        if inferred_required:
            req_skills = inferred_required
        else:
            req_skills = [s for s in all_desc_skills if s not in inferred_preferred]

    if explicit_preferred:
        pref_skills = []
        req_lower = {s.lower() for s in req_skills}
        seen_p = set()
        for s in explicit_preferred:
            norm = normalize_skill_name(s)
            if norm and norm.lower() not in req_lower and norm.lower() not in seen_p:
                seen_p.add(norm.lower())
                pref_skills.append(norm)
    else:
        req_lower = {s.lower() for s in req_skills}
        pref_skills = [s for s in inferred_preferred if s.lower() not in req_lower]

    # Ensure if required is still empty, fall back to any skills extracted from title+description
    if not req_skills and all_desc_skills:
        req_skills = all_desc_skills

    # Experience requirement extraction
    exp_text = explicit_experience.strip() if explicit_experience else None
    min_exp_years: Optional[float] = None
    search_target = f"{exp_text or ''}\n{description}".lower()
    exp_match = re.search(r"(\d+(?:\.\d+)?)\s*\+?\s*(?:-\s*\d+\s*)?(?:years?|yrs?)", search_target)
    if exp_match:
        val = float(exp_match.group(1))
        if val <= 30:
            min_exp_years = val
            if not exp_text:
                exp_text = f"{exp_match.group(0)}"

    return {
        "required_skills": req_skills,
        "preferred_skills": pref_skills,
        "experience_requirement": exp_text,
        "min_experience_years": min_exp_years,
        "responsibilities": responsibilities[:8],
    }


def get_learning_suggestions(missing_skills: List[str]) -> List[Dict[str, object]]:
    """Return structured learning topic suggestions for missing technical skills."""
    suggestions: List[Dict[str, object]] = []
    for skill in missing_skills:
        category = CANONICAL_TO_CATEGORY.get(skill, "Technical Skill")
        topics = LEARNING_TOPICS.get(
            skill,
            [
                f"Core fundamentals and syntax of {skill}",
                f"Hands-on mini-project applying {skill} in a production workflow",
                f"Testing and debugging best practices with {skill}",
            ],
        )
        suggestions.append(
            {
                "skill": skill,
                "category": category,
                "recommended_topics": topics,
            }
        )
    return suggestions
