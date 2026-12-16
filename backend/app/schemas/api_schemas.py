from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, EmailStr, Field, field_validator


# --- Auth & User Schemas ---

class MatchingWeights(BaseModel):
    skill_overlap: float = Field(0.35, ge=0.0, le=1.0)
    semantic_similarity: float = Field(0.30, ge=0.0, le=1.0)
    tfidf_cosine: float = Field(0.15, ge=0.0, le=1.0)
    experience: float = Field(0.12, ge=0.0, le=1.0)
    education: float = Field(0.08, ge=0.0, le=1.0)

    def normalized(self) -> Dict[str, float]:
        raw = self.model_dump()
        total = sum(raw.values())
        if total <= 0:
            return {
                "skill_overlap": 0.35,
                "semantic_similarity": 0.30,
                "tfidf_cosine": 0.15,
                "experience": 0.12,
                "education": 0.08,
            }
        return {k: round(v / total, 4) for k, v in raw.items()}


class UserRegisterRequest(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)
    organization: Optional[str] = Field(None, max_length=160)
    role_title: Optional[str] = Field(None, max_length=120)


class UserLoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1, max_length=128)


class UserProfileUpdate(BaseModel):
    full_name: Optional[str] = Field(None, min_length=2, max_length=120)
    organization: Optional[str] = Field(None, max_length=160)
    role_title: Optional[str] = Field(None, max_length=120)
    default_weights: Optional[MatchingWeights] = None


class PasswordChangeRequest(BaseModel):
    current_password: str = Field(..., min_length=1)
    new_password: str = Field(..., min_length=8, max_length=128)


class UserOut(BaseModel):
    id: int
    full_name: str
    email: str
    organization: Optional[str] = None
    role_title: Optional[str] = None
    default_weights: Dict[str, float]
    created_at: datetime

    model_config = {"from_attributes": True}


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


# --- Resume & Extraction Schemas ---

class EducationEntry(BaseModel):
    degree: str
    institution: Optional[str] = None
    year: Optional[str] = None
    raw_line: str


class ExperienceEntry(BaseModel):
    title: Optional[str] = None
    company: Optional[str] = None
    duration: Optional[str] = None
    summary: str


class CandidateProfileOut(BaseModel):
    candidate_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    education: List[Dict[str, Any]] = []
    experience: List[Dict[str, Any]] = []
    experience_years: Optional[float] = None
    technical_skills: List[str] = []
    soft_skills: List[str] = []
    categorized_skills: Dict[str, List[str]] = {}
    projects: List[str] = []
    certifications: List[str] = []
    unavailable_fields: List[str] = []

    model_config = {"from_attributes": True}


class ResumeOut(BaseModel):
    id: int
    filename: str
    file_type: str
    file_size_bytes: int
    raw_text: str
    created_at: datetime
    profile: Optional[CandidateProfileOut] = None

    model_config = {"from_attributes": True}


class ResumeSummaryOut(BaseModel):
    id: int
    filename: str
    file_type: str
    file_size_bytes: int
    created_at: datetime
    candidate_name: Optional[str] = None
    email: Optional[str] = None
    experience_years: Optional[float] = None
    technical_skills_count: int = 0
    soft_skills_count: int = 0


# --- Job Description Schemas ---

class JobAnalyzeRequest(BaseModel):
    title: str = Field(..., min_length=2, max_length=200)
    company: Optional[str] = Field(None, max_length=160)
    raw_text: str = Field(..., min_length=30, max_length=50000)

    @field_validator("raw_text")
    @classmethod
    def check_non_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Job description text cannot be empty.")
        return value.strip()


class JobDescriptionOut(BaseModel):
    id: int
    title: str
    company: Optional[str] = None
    raw_text: str
    required_skills: List[str]
    preferred_skills: List[str]
    technical_requirements: List[str]
    non_technical_requirements: List[str]
    min_experience_years: Optional[float] = None
    education_requirements: List[str]
    created_at: datetime

    model_config = {"from_attributes": True}


# --- Analysis & Matching Schemas ---

class RunAnalysisRequest(BaseModel):
    resume_id: int
    job_description_id: int
    weights: Optional[MatchingWeights] = None


class RecommendationItem(BaseModel):
    category: str
    priority: str
    title: str
    detail: str


class AnalysisResultOut(BaseModel):
    id: int
    resume_id: int
    job_description_id: int
    resume_filename: Optional[str] = None
    candidate_name: Optional[str] = None
    job_title: Optional[str] = None
    overall_score: float
    tfidf_score: float
    semantic_score: float
    skill_overlap_score: float
    experience_score: float
    education_score: float
    weights_used: Dict[str, float]
    matched_skills: List[str]
    missing_required_skills: List[str]
    missing_preferred_skills: List[str]
    extra_resume_skills: List[str]
    recommended_learning_areas: List[str]
    recommendations: List[RecommendationItem]
    score_explanation: Dict[str, Any]
    score_disclaimer: str = (
        "HireLens Match Score is an explainable NLP composite metric derived from skill overlap, "
        "semantic embedding similarity, TF-IDF cosine similarity, experience, and education alignment. "
        "It is distinct from proprietary third-party ATS keyword filters and serves as decision support only."
    )
    created_at: datetime


# --- Candidate Comparison Schemas ---

class ComparisonCreateRequest(BaseModel):
    title: Optional[str] = Field(None, max_length=200)
    job_description_id: int
    resume_ids: List[int] = Field(..., min_length=2, max_length=25)
    weights: Optional[MatchingWeights] = None


class RankedCandidateOut(BaseModel):
    rank: int
    analysis_id: int
    resume_id: int
    filename: str
    candidate_name: Optional[str] = None
    overall_score: float
    skill_overlap_score: float
    semantic_score: float
    tfidf_score: float
    experience_score: float
    education_score: float
    experience_years: Optional[float] = None
    matched_skills: List[str]
    missing_required_skills: List[str]


class ComparisonOut(BaseModel):
    id: int
    title: str
    job_description_id: int
    job_title: str
    weights_used: Dict[str, float]
    decision_support_notice: str = (
        "Candidate rankings are decision-support signals based on text and skill alignment. "
        "They are not automated hiring decisions and should be reviewed alongside interviews and portfolio work."
    )
    ranked_candidates: List[RankedCandidateOut]
    created_at: datetime


# --- Analytics Schemas ---

class DashboardAnalyticsOut(BaseModel):
    total_resumes: int
    total_jobs: int
    total_analyses: int
    average_match_score: float
    top_identified_skills: List[Dict[str, Any]]
    top_skill_gaps: List[Dict[str, Any]]
    score_distribution: List[Dict[str, Any]]
    recent_analyses: List[Dict[str, Any]]
    candidate_comparison_chart: List[Dict[str, Any]]
