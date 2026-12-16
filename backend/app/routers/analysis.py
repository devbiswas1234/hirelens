from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.db_models import AnalysisResult, User
from app.schemas.api_schemas import AnalysisResultOut, RunAnalysisRequest
from app.services.analysis_service import execute_match_analysis, serialize_analysis

router = APIRouter(prefix="/api/analyses", tags=["Match Analysis"])


@router.post("/run", response_model=AnalysisResultOut, status_code=status.HTTP_201_CREATED)
def run_analysis(
    payload: RunAnalysisRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    weights = payload.weights.normalized() if payload.weights else None
    analysis = execute_match_analysis(
        db=db,
        user=current_user,
        resume_id=payload.resume_id,
        job_description_id=payload.job_description_id,
        weights=weights,
    )
    return serialize_analysis(analysis)


@router.get("", response_model=List[AnalysisResultOut])
def list_analyses(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    rows = (
        db.query(AnalysisResult)
        .filter(AnalysisResult.user_id == current_user.id)
        .order_by(AnalysisResult.created_at.desc())
        .all()
    )
    return [serialize_analysis(row) for row in rows]


@router.get("/{analysis_id}", response_model=AnalysisResultOut)
def get_analysis(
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
    return serialize_analysis(analysis)


@router.delete("/{analysis_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_analysis(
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
    db.delete(analysis)
    db.commit()
    return None
