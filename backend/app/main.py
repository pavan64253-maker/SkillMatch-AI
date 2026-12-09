"""FastAPI application entry point for SkillMatch AI."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.core.database import verify_db_connection
from app.routers import analysis, auth, dashboard, history, jobs, ml_models, resumes, users

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)
settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Validate configuration, upload paths, and database connectivity at startup."""
    settings.upload_path.mkdir(parents=True, exist_ok=True)
    db_ok = verify_db_connection()
    if db_ok:
        logger.info("Database connection verified successfully.")
    else:
        logger.warning(
            "Database connection could not be verified at startup. "
            "Check .env DB_HOST/DB_PORT/DB_USER/DB_PASSWORD/DB_NAME and ensure MySQL is running."
        )
    yield


app = FastAPI(
    title=settings.APP_NAME,
    description="AI-Powered Resume-to-Job Skill Matcher Using NLP, Sentence-BERT, Supervised ML, K-Means, and SHAP.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

prefix = settings.API_V1_PREFIX
app.include_router(auth.router, prefix=prefix)
app.include_router(users.router, prefix=prefix)
app.include_router(resumes.router, prefix=prefix)
app.include_router(jobs.router, prefix=prefix)
app.include_router(analysis.router, prefix=prefix)
app.include_router(dashboard.router, prefix=prefix)
app.include_router(history.history_router, prefix=prefix)
app.include_router(history.reports_router, prefix=prefix)
app.include_router(ml_models.router, prefix=prefix)


@app.get("/api/health", tags=["Health"])
def health_check():
    """Health check endpoint verifying API readiness and ML model availability."""
    models_dir = settings.ml_models_path
    models_ready = (models_dir / "random_forest.joblib").exists()
    return {
        "status": "ok",
        "app": settings.APP_NAME,
        "ml_models_ready": models_ready,
    }
