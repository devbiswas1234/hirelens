from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.db_models import AnalysisResult, CandidateComparison, Resume, User
from app.services.report_generator import (
    generate_analysis_pdf_bytes,
    generate_comparison_csv,
    generate_skill_summary_csv,
)

router = APIRouter(prefix="/api/reports", tags=["Reports"])


@router.get("/analysis/{analysis_id}/pdf")
def download_analysis_pdf(
    analysis_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    analysis = (
        db.query(AnalysisResult)
        .filter(AnalysisResult.id == analysis_id, AnalysisResult.user_id == current_user.id)
        .first()
    )
    if not analysis:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Analysis #{analysis_id} not found.",
        )

    pdf_bytes = generate_analysis_pdf_bytes(analysis)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="hirelens_analysis_{analysis_id}.pdf"'
        },
    )


@router.get("/comparison/{comparison_id}/csv")
def download_comparison_csv(
    comparison_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    comparison = (
        db.query(CandidateComparison)
        .filter(
            CandidateComparison.id == comparison_id,
            CandidateComparison.user_id == current_user.id,
        )
        .first()
    )
    if not comparison:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Comparison #{comparison_id} not found.",
        )

    csv_content = generate_comparison_csv(comparison)
    return Response(
        content=csv_content,
        media_type="text/csv",
        headers={
            "Content-Disposition": f'attachment; filename="hirelens_comparison_{comparison_id}.csv"'
        },
    )


@router.get("/resume/{resume_id}/skills.csv")
def download_skill_summary_csv(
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

    csv_content = generate_skill_summary_csv(resume)
    return Response(
        content=csv_content,
        media_type="text/csv",
        headers={
            "Content-Disposition": f'attachment; filename="hirelens_skills_resume_{resume_id}.csv"'
        },
    )
