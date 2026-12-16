from typing import Optional

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import create_access_token, hash_password, verify_password
from app.models.db_models import DEFAULT_WEIGHTS, User
from app.schemas.api_schemas import (
    PasswordChangeRequest,
    UserLoginRequest,
    UserProfileUpdate,
    UserRegisterRequest,
)


def register_user(db: Session, payload: UserRegisterRequest) -> tuple[User, str]:
    normalized_email = payload.email.strip().lower()
    existing = db.query(User).filter(User.email == normalized_email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        )

    user = User(
        full_name=payload.full_name.strip(),
        email=normalized_email,
        hashed_password=hash_password(payload.password),
        organization=payload.organization.strip() if payload.organization else None,
        role_title=payload.role_title.strip() if payload.role_title else None,
        default_weights=dict(DEFAULT_WEIGHTS),
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_access_token(subject=str(user.id), extra_claims={"email": user.email})
    return user, token


def authenticate_user(db: Session, payload: UserLoginRequest) -> tuple[User, str]:
    normalized_email = payload.email.strip().lower()
    user = db.query(User).filter(User.email == normalized_email).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This account has been deactivated.",
        )
    token = create_access_token(subject=str(user.id), extra_claims={"email": user.email})
    return user, token


def update_user_profile(db: Session, user: User, payload: UserProfileUpdate) -> User:
    if payload.full_name is not None:
        user.full_name = payload.full_name.strip()
    if payload.organization is not None:
        user.organization = payload.organization.strip() or None
    if payload.role_title is not None:
        user.role_title = payload.role_title.strip() or None
    if payload.default_weights is not None:
        user.default_weights = payload.default_weights.normalized()

    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def change_user_password(db: Session, user: User, payload: PasswordChangeRequest) -> None:
    if not verify_password(payload.current_password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect.",
        )
    user.hashed_password = hash_password(payload.new_password)
    db.add(user)
    db.commit()
