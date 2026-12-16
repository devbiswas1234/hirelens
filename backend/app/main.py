from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.core.database import init_db
from app.routers import analysis, analytics, auth, comparisons, jobs, reports, resumes


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    yield


settings = get_settings()

app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    description=(
        "AI-powered resume parsing, skill extraction, job description analysis, "
        "multi-algorithm matching, candidate comparison, and report generation API."
    ),
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(resumes.router)
app.include_router(jobs.router)
app.include_router(analysis.router)
app.include_router(comparisons.router)
app.include_router(analytics.router)
app.include_router(reports.router)


@app.get("/api/health", tags=["System"])
def health_check():
    return {"status": "ok", "service": "HireLens API", "version": "1.0.0"}
