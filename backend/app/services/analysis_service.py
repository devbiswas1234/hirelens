from typing import Dict, List, Optional

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.db_models import AnalysisResult, JobDescription, Resume, Skill, User
from app.services.matching_engine import compute_match_analysis
from app.services.recommender import generate_recommendations
from app.services.skill_dictionary import skill_dictionary


def sync_skills_catalog(db: Session, skill_names: List[str]) -> List[Skill]:
    """Ensure canonical skills exist in the skills table and return their ORM rows."""
    if not skill_names:
        return []
    normalized_map = {name.lower(): name for name in skill_names}
    existing = db.query(Skill).filter(Skill.name.in_(list(normalized_map.keys()))).all()
    existing_by_key = {s.name: s for s in existing}

    result: List[Skill] = list(existing)
    for key, canonical in normalized_map.items():
        if key not in existing_by_key:
            entry = skill_dictionary.get(canonical)
            skill = Skill(
                name=key,
                canonical_name=canonical,
                category=entry.category if entry else "General",
                is_technical=entry.is_technical if entry else True,
            )
            db.add(skill)
            db.flush()
            result.append(skill)
    return result


def execute_match_analysis(
    db: Session,
    user: User,
    resume_id: int,
    job_description_id: int,
    weights: Optional[Dict[str, float]] = None,
) -> AnalysisResult:
    """Run NLP matching between a user's resume and job description and persist the result."""
    resume = (
        db.query(Resume)
        .filter(Resume.id == resume_id, Resume.user_id == user.id)
        .first()
    )
    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Resume #{resume_id} not found.",
        )

    job = (
        db.query(JobDescription)
        .filter(JobDescription.id == job_description_id, JobDescription.user_id == user.id)
        .first()
    )
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job description #{job_description_id} not found.",
        )

    profile = resume.profile
    resume_skills = sorted(
        set((profile.technical_skills if profile else []) + (profile.soft_skills if profile else []))
    )
    profile_dict = {
        "experience": profile.experience if profile else [],
        "projects": profile.projects if profile else [],
        "education": profile.education if profile else [],
        "experience_years": profile.experience_years if profile else None,
    }

    effective_weights = weights or user.default_weights
    match_data = compute_match_analysis(
        resume_raw=resume.raw_text,
        resume_cleaned=resume.cleaned_text,
        resume_skills=resume_skills,
        candidate_exp_years=profile_dict["experience_years"],
        candidate_education=profile_dict["education"],
        jd_raw=job.raw_text,
        jd_cleaned=job.cleaned_text,
        required_skills=job.required_skills,
        preferred_skills=job.preferred_skills,
        min_experience_years=job.min_experience_years,
        education_requirements=job.education_requirements,
        weights=effective_weights,
    )

    recommendations = generate_recommendations(
        resume_raw=resume.raw_text,
        profile=profile_dict,
        match_result=match_data,
        job_title=job.title,
    )

    analysis = AnalysisResult(
        user_id=user.id,
        resume_id=resume.id,
        job_description_id=job.id,
        overall_score=match_data["overall_score"],
        tfidf_score=match_data["tfidf_score"],
        semantic_score=match_data["semantic_score"],
        skill_overlap_score=match_data["skill_overlap_score"],
        experience_score=match_data["experience_score"],
        education_score=match_data["education_score"],
        weights_used=match_data["weights_used"],
        matched_skills=match_data["matched_skills"],
        missing_required_skills=match_data["missing_required_skills"],
        missing_preferred_skills=match_data["missing_preferred_skills"],
        extra_resume_skills=match_data["extra_resume_skills"],
        recommended_learning_areas=match_data["recommended_learning_areas"],
        recommendations=recommendations,
        score_explanation=match_data["score_explanation"],
    )
    db.add(analysis)
    db.commit()
    db.refresh(analysis)
    return analysis


def serialize_analysis(analysis: AnalysisResult) -> dict:
    resume = analysis.resume
    job = analysis.job_description
    profile = resume.profile if resume else None
    return {
        "id": analysis.id,
        "resume_id": analysis.resume_id,
        "job_description_id": analysis.job_description_id,
        "resume_filename": resume.filename if resume else None,
        "candidate_name": profile.candidate_name if profile else None,
        "job_title": job.title if job else None,
        "overall_score": analysis.overall_score,
        "tfidf_score": analysis.tfidf_score,
        "semantic_score": analysis.semantic_score,
        "skill_overlap_score": analysis.skill_overlap_score,
        "experience_score": analysis.experience_score,
        "education_score": analysis.education_score,
        "weights_used": analysis.weights_used,
        "matched_skills": analysis.matched_skills,
        "missing_required_skills": analysis.missing_required_skills,
        "missing_preferred_skills": analysis.missing_preferred_skills,
        "extra_resume_skills": analysis.extra_resume_skills,
        "recommended_learning_areas": analysis.recommended_learning_areas,
        "recommendations": analysis.recommendations,
        "score_explanation": analysis.score_explanation,
        "created_at": analysis.created_at,
    }
