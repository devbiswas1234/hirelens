from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    JSON,
    String,
    Table,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


DEFAULT_WEIGHTS: Dict[str, float] = {
    "skill_overlap": 0.35,
    "semantic_similarity": 0.30,
    "tfidf_cosine": 0.15,
    "experience": 0.12,
    "education": 0.08,
}


resume_skill_association = Table(
    "resume_skills",
    Base.metadata,
    Column("resume_id", ForeignKey("resumes.id", ondelete="CASCADE"), primary_key=True),
    Column("skill_id", ForeignKey("skills.id", ondelete="CASCADE"), primary_key=True),
    Column("source_type", String(32), default="technical", nullable=False),
)

job_skill_association = Table(
    "job_skills",
    Base.metadata,
    Column("job_description_id", ForeignKey("job_descriptions.id", ondelete="CASCADE"), primary_key=True),
    Column("skill_id", ForeignKey("skills.id", ondelete="CASCADE"), primary_key=True),
    Column("requirement_level", String(32), default="required", nullable=False),
)


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    organization: Mapped[Optional[str]] = mapped_column(String(160), nullable=True)
    role_title: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    default_weights: Mapped[Dict[str, float]] = mapped_column(
        JSON, default=lambda: dict(DEFAULT_WEIGHTS), nullable=False
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False
    )

    resumes: Mapped[List["Resume"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    job_descriptions: Mapped[List["JobDescription"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    analyses: Mapped[List["AnalysisResult"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    comparisons: Mapped[List["CandidateComparison"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )


class Skill(Base):
    __tablename__ = "skills"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, index=True, nullable=False)
    canonical_name: Mapped[str] = mapped_column(String(100), nullable=False)
    category: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    is_technical: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    resumes: Mapped[List["Resume"]] = relationship(
        secondary=resume_skill_association, back_populates="skills"
    )
    job_descriptions: Mapped[List["JobDescription"]] = relationship(
        secondary=job_skill_association, back_populates="skills"
    )


class Resume(Base):
    __tablename__ = "resumes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    stored_path: Mapped[str] = mapped_column(String(500), nullable=False)
    file_type: Mapped[str] = mapped_column(String(16), nullable=False)
    file_size_bytes: Mapped[int] = mapped_column(Integer, nullable=False)
    raw_text: Mapped[str] = mapped_column(Text, nullable=False)
    cleaned_text: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)

    user: Mapped["User"] = relationship(back_populates="resumes")
    profile: Mapped[Optional["CandidateProfile"]] = relationship(
        back_populates="resume", uselist=False, cascade="all, delete-orphan"
    )
    skills: Mapped[List["Skill"]] = relationship(
        secondary=resume_skill_association, back_populates="resumes"
    )
    analyses: Mapped[List["AnalysisResult"]] = relationship(
        back_populates="resume", cascade="all, delete-orphan"
    )


class CandidateProfile(Base):
    __tablename__ = "candidate_profiles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    resume_id: Mapped[int] = mapped_column(
        ForeignKey("resumes.id", ondelete="CASCADE"), unique=True, index=True
    )
    candidate_name: Mapped[Optional[str]] = mapped_column(String(160), nullable=True)
    email: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    phone: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    education: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    experience: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    experience_years: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    technical_skills: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    soft_skills: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    categorized_skills: Mapped[Dict[str, List[str]]] = mapped_column(
        JSON, default=dict, nullable=False
    )
    projects: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    certifications: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    unavailable_fields: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    extracted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)

    resume: Mapped["Resume"] = relationship(back_populates="profile")


class JobDescription(Base):
    __tablename__ = "job_descriptions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    company: Mapped[Optional[str]] = mapped_column(String(160), nullable=True)
    raw_text: Mapped[str] = mapped_column(Text, nullable=False)
    cleaned_text: Mapped[str] = mapped_column(Text, nullable=False)
    required_skills: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    preferred_skills: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    technical_requirements: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    non_technical_requirements: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    min_experience_years: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    education_requirements: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)

    user: Mapped["User"] = relationship(back_populates="job_descriptions")
    skills: Mapped[List["Skill"]] = relationship(
        secondary=job_skill_association, back_populates="job_descriptions"
    )
    analyses: Mapped[List["AnalysisResult"]] = relationship(
        back_populates="job_description", cascade="all, delete-orphan"
    )
    comparisons: Mapped[List["CandidateComparison"]] = relationship(
        back_populates="job_description", cascade="all, delete-orphan"
    )


class AnalysisResult(Base):
    __tablename__ = "analysis_results"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    resume_id: Mapped[int] = mapped_column(ForeignKey("resumes.id", ondelete="CASCADE"), index=True)
    job_description_id: Mapped[int] = mapped_column(
        ForeignKey("job_descriptions.id", ondelete="CASCADE"), index=True
    )

    overall_score: Mapped[float] = mapped_column(Float, nullable=False)
    tfidf_score: Mapped[float] = mapped_column(Float, nullable=False)
    semantic_score: Mapped[float] = mapped_column(Float, nullable=False)
    skill_overlap_score: Mapped[float] = mapped_column(Float, nullable=False)
    experience_score: Mapped[float] = mapped_column(Float, nullable=False)
    education_score: Mapped[float] = mapped_column(Float, nullable=False)

    weights_used: Mapped[Dict[str, float]] = mapped_column(JSON, nullable=False)
    matched_skills: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    missing_required_skills: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    missing_preferred_skills: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    extra_resume_skills: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    recommended_learning_areas: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    recommendations: Mapped[List[Dict[str, str]]] = mapped_column(JSON, default=list, nullable=False)
    score_explanation: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)

    user: Mapped["User"] = relationship(back_populates="analyses")
    resume: Mapped["Resume"] = relationship(back_populates="analyses")
    job_description: Mapped["JobDescription"] = relationship(back_populates="analyses")


class CandidateComparison(Base):
    __tablename__ = "candidate_comparisons"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    job_description_id: Mapped[int] = mapped_column(
        ForeignKey("job_descriptions.id", ondelete="CASCADE"), index=True
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    weights_used: Mapped[Dict[str, float]] = mapped_column(JSON, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)

    user: Mapped["User"] = relationship(back_populates="comparisons")
    job_description: Mapped["JobDescription"] = relationship(back_populates="comparisons")
    items: Mapped[List["ComparisonItem"]] = relationship(
        back_populates="comparison",
        cascade="all, delete-orphan",
        order_by="ComparisonItem.rank_position",
    )


class ComparisonItem(Base):
    __tablename__ = "comparison_items"
    __table_args__ = (
        UniqueConstraint("comparison_id", "resume_id", name="uq_comparison_resume"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    comparison_id: Mapped[int] = mapped_column(
        ForeignKey("candidate_comparisons.id", ondelete="CASCADE"), index=True
    )
    analysis_id: Mapped[int] = mapped_column(
        ForeignKey("analysis_results.id", ondelete="CASCADE"), index=True
    )
    resume_id: Mapped[int] = mapped_column(
        ForeignKey("resumes.id", ondelete="CASCADE"), index=True
    )
    rank_position: Mapped[int] = mapped_column(Integer, nullable=False)

    comparison: Mapped["CandidateComparison"] = relationship(back_populates="items")
    analysis: Mapped["AnalysisResult"] = relationship()
    resume: Mapped["Resume"] = relationship()
