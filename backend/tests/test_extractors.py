from app.services.info_extractor import extract_candidate_profile
from app.services.jd_analyzer import analyze_job_description
from app.services.skill_extractor import extract_skills


def test_skill_extraction_categorization():
    text = (
        "Experienced in Python, FastAPI, PostgreSQL, Docker, Sentence Transformers, "
        "C++, React, and cross-functional Communication."
    )
    result = extract_skills(text)
    assert "Python" in result["technical_skills"]
    assert "FastAPI" in result["technical_skills"]
    assert "PostgreSQL" in result["technical_skills"]
    assert "C++" in result["technical_skills"]
    assert "Communication" in result["soft_skills"]


def test_candidate_profile_does_not_fabricate_missing_fields():
    sparse_resume = """
    Python Developer
    Skills: Python, FastAPI, SQL
    """
    profile = extract_candidate_profile(sparse_resume)
    assert profile["email"] is None
    assert profile["phone"] is None
    assert profile["experience_years"] is None
    assert "email" in profile["unavailable_fields"]
    assert "phone" in profile["unavailable_fields"]
    assert "Python" in profile["technical_skills"]


def test_candidate_profile_extracts_real_fields():
    resume_text = """
    Priya Nair
    priya.nair@example.com | +1 415 555 0148

    SUMMARY
    ML Engineer with 5+ years of experience in NLP and Python.

    WORK EXPERIENCE
    Senior ML Engineer | ClearText AI (2021 - Present)
    - Built FastAPI and PyTorch microservices.

    EDUCATION
    Master of Science in Computer Science, University of Washington (2020)

    PROJECTS
    - Semantic Search Engine built with Sentence Transformers and FAISS.

    CERTIFICATIONS
    AWS Certified Machine Learning
    """
    profile = extract_candidate_profile(resume_text)
    assert profile["candidate_name"] == "Priya Nair"
    assert profile["email"] == "priya.nair@example.com"
    assert profile["phone"] is not None
    assert profile["experience_years"] == 5.0
    assert len(profile["education"]) >= 1
    assert len(profile["projects"]) >= 1
    assert len(profile["certifications"]) >= 1


def test_jd_analyzer_splits_required_and_preferred():
    jd = """
    Senior AI Engineer
    Required Qualifications:
    - 4+ years of experience in software engineering.
    - Bachelor's degree in Computer Science.
    - Proficiency in Python, FastAPI, PostgreSQL, and PyTorch.

    Preferred Qualifications (Nice to have):
    - Experience with Kubernetes, Terraform, and LangChain.
    """
    parsed = analyze_job_description(jd)
    assert "Python" in parsed["required_skills"]
    assert "FastAPI" in parsed["required_skills"]
    assert "Kubernetes" in parsed["preferred_skills"]
    assert "Terraform" in parsed["preferred_skills"]
    assert parsed["min_experience_years"] == 4.0
    assert len(parsed["education_requirements"]) >= 1
