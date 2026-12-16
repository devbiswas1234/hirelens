from collections import Counter
from typing import Any, Dict, List

from sqlalchemy.orm import Session

from app.models.db_models import AnalysisResult, JobDescription, Resume, User


def build_dashboard_analytics(db: Session, user: User) -> Dict[str, Any]:
    """Aggregate real recruitment analytics for the authenticated user."""
    resumes = (
        db.query(Resume)
        .filter(Resume.user_id == user.id)
        .order_by(Resume.created_at.desc())
        .all()
    )
    jobs = db.query(JobDescription).filter(JobDescription.user_id == user.id).all()
    analyses = (
        db.query(AnalysisResult)
        .filter(AnalysisResult.user_id == user.id)
        .order_by(AnalysisResult.created_at.desc())
        .all()
    )

    avg_score = (
        round(sum(a.overall_score for a in analyses) / len(analyses), 1)
        if analyses
        else 0.0
    )

    # Top identified skills across resumes
    skill_counter: Counter[str] = Counter()
    for r in resumes:
        if r.profile:
            for s in set(r.profile.technical_skills + r.profile.soft_skills):
                skill_counter[s] += 1

    top_identified_skills = [
        {"skill": skill, "count": count}
        for skill, count in skill_counter.most_common(10)
    ]

    # Top missing required skills across analyses
    gap_counter: Counter[str] = Counter()
    for a in analyses:
        for s in a.missing_required_skills:
            gap_counter[s] += 1

    top_skill_gaps = [
        {"skill": skill, "count": count}
        for skill, count in gap_counter.most_common(10)
    ]

    # Score distribution buckets
    buckets = {
        "0-39%": 0,
        "40-59%": 0,
        "60-79%": 0,
        "80-100%": 0,
    }
    for a in analyses:
        if a.overall_score < 40:
            buckets["0-39%"] += 1
        elif a.overall_score < 60:
            buckets["40-59%"] += 1
        elif a.overall_score < 80:
            buckets["60-79%"] += 1
        else:
            buckets["80-100%"] += 1

    score_distribution = [{"range": k, "count": v} for k, v in buckets.items()]

    recent_analyses: List[Dict[str, Any]] = []
    candidate_comparison_chart: List[Dict[str, Any]] = []
    for a in analyses[:8]:
        r = a.resume
        p = r.profile if r else None
        j = a.job_description
        cand_label = (p.candidate_name if p and p.candidate_name else r.filename if r else f"Resume #{a.resume_id}")
        recent_analyses.append(
            {
                "id": a.id,
                "candidate_name": cand_label,
                "resume_filename": r.filename if r else None,
                "job_title": j.title if j else f"Job #{a.job_description_id}",
                "overall_score": a.overall_score,
                "skill_overlap_score": a.skill_overlap_score,
                "semantic_score": a.semantic_score,
                "created_at": a.created_at.isoformat(),
            }
        )
        candidate_comparison_chart.append(
            {
                "name": cand_label[:18],
                "overall": a.overall_score,
                "skills": a.skill_overlap_score,
                "semantic": a.semantic_score,
            }
        )

    return {
        "total_resumes": len(resumes),
        "total_jobs": len(jobs),
        "total_analyses": len(analyses),
        "average_match_score": avg_score,
        "top_identified_skills": top_identified_skills,
        "top_skill_gaps": top_skill_gaps,
        "score_distribution": score_distribution,
        "recent_analyses": recent_analyses,
        "candidate_comparison_chart": candidate_comparison_chart,
    }
