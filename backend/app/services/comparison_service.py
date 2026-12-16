from typing import Dict, List, Optional

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.db_models import (
    CandidateComparison,
    ComparisonItem,
    JobDescription,
    User,
)
from app.services.analysis_service import execute_match_analysis
from app.services.matching_engine import normalize_weights


def create_candidate_comparison(
    db: Session,
    user: User,
    job_description_id: int,
    resume_ids: List[int],
    title: Optional[str] = None,
    weights: Optional[Dict[str, float]] = None,
) -> CandidateComparison:
    """Analyze multiple resumes against the same job description and rank them."""
    unique_resume_ids = list(dict.fromkeys(resume_ids))
    if len(unique_resume_ids) < 2:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Select at least 2 distinct resumes to compare.",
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

    effective_weights = normalize_weights(weights or user.default_weights)
    analyses = [
        execute_match_analysis(
            db=db,
            user=user,
            resume_id=rid,
            job_description_id=job.id,
            weights=effective_weights,
        )
        for rid in unique_resume_ids
    ]

    # Sort descending by overall_score, tie-breaking by skill_overlap_score then semantic_score
    analyses.sort(
        key=lambda a: (a.overall_score, a.skill_overlap_score, a.semantic_score),
        reverse=True,
    )

    comparison = CandidateComparison(
        user_id=user.id,
        job_description_id=job.id,
        title=(title.strip() if title and title.strip() else f"{job.title} — {len(analyses)} Candidates"),
        weights_used=effective_weights,
    )
    db.add(comparison)
    db.flush()

    for idx, analysis in enumerate(analyses, start=1):
        item = ComparisonItem(
            comparison_id=comparison.id,
            analysis_id=analysis.id,
            resume_id=analysis.resume_id,
            rank_position=idx,
        )
        db.add(item)

    db.commit()
    db.refresh(comparison)
    return comparison


def serialize_comparison(comparison: CandidateComparison) -> dict:
    ranked = []
    for item in comparison.items:
        a = item.analysis
        r = item.resume
        p = r.profile if r else None
        ranked.append(
            {
                "rank": item.rank_position,
                "analysis_id": a.id,
                "resume_id": r.id,
                "filename": r.filename,
                "candidate_name": p.candidate_name if p else None,
                "overall_score": a.overall_score,
                "skill_overlap_score": a.skill_overlap_score,
                "semantic_score": a.semantic_score,
                "tfidf_score": a.tfidf_score,
                "experience_score": a.experience_score,
                "education_score": a.education_score,
                "experience_years": p.experience_years if p else None,
                "matched_skills": a.matched_skills,
                "missing_required_skills": a.missing_required_skills,
            }
        )

    return {
        "id": comparison.id,
        "title": comparison.title,
        "job_description_id": comparison.job_description_id,
        "job_title": comparison.job_description.title if comparison.job_description else "",
        "weights_used": comparison.weights_used,
        "ranked_candidates": ranked,
        "created_at": comparison.created_at,
    }
