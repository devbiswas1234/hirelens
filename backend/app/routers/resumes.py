from pathlib import Path
from typing import List
import uuid

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.db_models import CandidateProfile, Resume, User
from app.schemas.api_schemas import ResumeOut, ResumeSummaryOut
from app.services.analysis_service import sync_skills_catalog
from app.services.document_parser import parse_resume_bytes
from app.services.info_extractor import extract_candidate_profile
from app.services.nlp_preprocessor import preprocess_for_matching

router = APIRouter(prefix="/api/resumes", tags=["Resumes"])


@router.post("/upload", response_model=ResumeOut, status_code=status.HTTP_201_CREATED)
async def upload_resume(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    content = await file.read()
    file_type, raw_text = parse_resume_bytes(file, content)
    cleaned_text = preprocess_for_matching(raw_text)
    extracted = extract_candidate_profile(raw_text)

    settings = get_settings()
    safe_stem = Path(file.filename or "resume").name
    stored_filename = f"{current_user.id}_{uuid.uuid4().hex[:10]}_{safe_stem}"
    stored_path = settings.UPLOAD_DIR / stored_filename
    stored_path.write_bytes(content)

    resume = Resume(
        user_id=current_user.id,
        filename=safe_stem,
        stored_path=str(stored_path),
        file_type=file_type,
        file_size_bytes=len(content),
        raw_text=raw_text,
        cleaned_text=cleaned_text,
    )
    db.add(resume)
    db.flush()

    profile = CandidateProfile(
        resume_id=resume.id,
        candidate_name=extracted["candidate_name"],
        email=extracted["email"],
        phone=extracted["phone"],
        education=extracted["education"],
        experience=extracted["experience"],
        experience_years=extracted["experience_years"],
        technical_skills=extracted["technical_skills"],
        soft_skills=extracted["soft_skills"],
        categorized_skills=extracted["categorized_skills"],
        projects=extracted["projects"],
        certifications=extracted["certifications"],
        unavailable_fields=extracted["unavailable_fields"],
    )
    db.add(profile)

    all_skill_names = sorted(set(extracted["technical_skills"] + extracted["soft_skills"]))
    resume.skills = sync_skills_catalog(db, all_skill_names)

    db.commit()
    db.refresh(resume)
    return resume


@router.get("", response_model=List[ResumeSummaryOut])
def list_resumes(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    resumes = (
        db.query(Resume)
        .filter(Resume.user_id == current_user.id)
        .order_by(Resume.created_at.desc())
        .all()
    )
    summaries: List[ResumeSummaryOut] = []
    for r in resumes:
        p = r.profile
        summaries.append(
            ResumeSummaryOut(
                id=r.id,
                filename=r.filename,
                file_type=r.file_type,
                file_size_bytes=r.file_size_bytes,
                created_at=r.created_at,
                candidate_name=p.candidate_name if p else None,
                email=p.email if p else None,
                experience_years=p.experience_years if p else None,
                technical_skills_count=len(p.technical_skills) if p else 0,
                soft_skills_count=len(p.soft_skills) if p else 0,
            )
        )
    return summaries


@router.get("/{resume_id}", response_model=ResumeOut)
def get_resume(
    resume_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    resume = (
        db.query(Resume)
        .filter(Resume.id == resume_id, Resume.user_id == current_user.id)
        .first()
    )
    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Resume #{resume_id} not found.",
        )
    return resume


@router.delete("/{resume_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_resume(
    resume_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    resume = (
        db.query(Resume)
        .filter(Resume.id == resume_id, Resume.user_id == current_user.id)
        .first()
    )
    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Resume #{resume_id} not found.",
        )

    stored = Path(resume.stored_path)
    if stored.exists():
        stored.unlink(missing_ok=True)

    db.delete(resume)
    db.commit()
    return None
