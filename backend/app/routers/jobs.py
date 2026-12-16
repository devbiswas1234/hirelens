from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.db_models import JobDescription, User
from app.schemas.api_schemas import JobAnalyzeRequest, JobDescriptionOut
from app.services.analysis_service import sync_skills_catalog
from app.services.jd_analyzer import analyze_job_description

router = APIRouter(prefix="/api/jobs", tags=["Job Descriptions"])


@router.post("/analyze", response_model=JobDescriptionOut, status_code=status.HTTP_201_CREATED)
def create_and_analyze_job(
    payload: JobAnalyzeRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    parsed = analyze_job_description(payload.raw_text)

    job = JobDescription(
        user_id=current_user.id,
        title=payload.title.strip(),
        company=payload.company.strip() if payload.company else None,
        raw_text=payload.raw_text,
        cleaned_text=parsed["cleaned_text"],
        required_skills=parsed["required_skills"],
        preferred_skills=parsed["preferred_skills"],
        technical_requirements=parsed["technical_requirements"],
        non_technical_requirements=parsed["non_technical_requirements"],
        min_experience_years=parsed["min_experience_years"],
        education_requirements=parsed["education_requirements"],
    )
    db.add(job)
    db.flush()

    all_job_skills = sorted(set(parsed["required_skills"] + parsed["preferred_skills"]))
    job.skills = sync_skills_catalog(db, all_job_skills)

    db.commit()
    db.refresh(job)
    return job


@router.get("", response_model=List[JobDescriptionOut])
def list_jobs(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return (
        db.query(JobDescription)
        .filter(JobDescription.user_id == current_user.id)
        .order_by(JobDescription.created_at.desc())
        .all()
    )


@router.get("/{job_id}", response_model=JobDescriptionOut)
def get_job(
    job_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    job = (
        db.query(JobDescription)
        .filter(JobDescription.id == job_id, JobDescription.user_id == current_user.id)
        .first()
    )
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job description #{job_id} not found.",
        )
    return job


@router.delete("/{job_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_job(
    job_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    job = (
        db.query(JobDescription)
        .filter(JobDescription.id == job_id, JobDescription.user_id == current_user.id)
        .first()
    )
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job description #{job_id} not found.",
        )
    db.delete(job)
    db.commit()
    return None
