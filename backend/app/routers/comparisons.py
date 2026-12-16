from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.db_models import CandidateComparison, User
from app.schemas.api_schemas import ComparisonCreateRequest, ComparisonOut
from app.services.comparison_service import create_candidate_comparison, serialize_comparison

router = APIRouter(prefix="/api/comparisons", tags=["Candidate Comparisons"])


@router.post("", response_model=ComparisonOut, status_code=status.HTTP_201_CREATED)
def run_comparison(
    payload: ComparisonCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    weights = payload.weights.normalized() if payload.weights else None
    comparison = create_candidate_comparison(
        db=db,
        user=current_user,
        job_description_id=payload.job_description_id,
        resume_ids=payload.resume_ids,
        title=payload.title,
        weights=weights,
    )
    return serialize_comparison(comparison)


@router.get("", response_model=List[ComparisonOut])
def list_comparisons(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    rows = (
        db.query(CandidateComparison)
        .filter(CandidateComparison.user_id == current_user.id)
        .order_by(CandidateComparison.created_at.desc())
        .all()
    )
    return [serialize_comparison(row) for row in rows]


@router.get("/{comparison_id}", response_model=ComparisonOut)
def get_comparison(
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
    return serialize_comparison(comparison)
