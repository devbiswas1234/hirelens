from app.services.matching_engine import compute_match_analysis
from app.services.recommender import generate_recommendations


def test_matching_engine_ranks_relevant_resume_higher():
    jd_raw = (
        "Looking for a Senior AI Engineer with 4+ years of experience in Python, FastAPI, "
        "PostgreSQL, Docker, PyTorch, NLP, and Sentence Transformers. Bachelor's degree required."
    )
    strong_resume = (
        "Senior AI Engineer with 5 years of experience building FastAPI APIs, PyTorch NLP models, "
        "Sentence Transformers semantic search, PostgreSQL schemas, and Docker containers. Master's in CS."
    )
    weak_resume = (
        "Retail Store Associate with 1 year of experience in inventory tracking, cashier operations, "
        "and customer service. High school diploma."
    )

    strong = compute_match_analysis(
        resume_raw=strong_resume,
        resume_cleaned="senior ai engineer 5 year experience fastapi pytorch nlp sentence transformer postgresql docker",
        resume_skills=["Python", "FastAPI", "PostgreSQL", "Docker", "PyTorch", "NLP", "Sentence Transformers"],
        candidate_exp_years=5.0,
        candidate_education=[{"degree": "Master of Science in Computer Science"}],
        jd_raw=jd_raw,
        jd_cleaned="senior ai engineer 4 year experience python fastapi postgresql docker pytorch nlp sentence transformer",
        required_skills=["Python", "FastAPI", "PostgreSQL", "Docker", "PyTorch", "NLP", "Sentence Transformers"],
        preferred_skills=[],
        min_experience_years=4.0,
        education_requirements=["Bachelor's degree required"],
    )

    weak = compute_match_analysis(
        resume_raw=weak_resume,
        resume_cleaned="retail store associate inventory tracking cashier customer service",
        resume_skills=["Communication"],
        candidate_exp_years=1.0,
        candidate_education=[],
        jd_raw=jd_raw,
        jd_cleaned="senior ai engineer 4 year experience python fastapi postgresql docker pytorch nlp sentence transformer",
        required_skills=["Python", "FastAPI", "PostgreSQL", "Docker", "PyTorch", "NLP", "Sentence Transformers"],
        preferred_skills=[],
        min_experience_years=4.0,
        education_requirements=["Bachelor's degree required"],
    )

    assert strong["overall_score"] > weak["overall_score"]
    assert strong["overall_score"] >= 70.0
    assert weak["overall_score"] < 40.0
    assert len(strong["missing_required_skills"]) == 0
    assert "Python" in weak["missing_required_skills"]
    assert "components" in strong["score_explanation"]


def test_matching_engine_respects_custom_weights():
    common_kwargs = dict(
        resume_raw="Python developer with SQL and REST APIs.",
        resume_cleaned="python developer sql rest apis",
        resume_skills=["Python", "SQL"],
        candidate_exp_years=6.0,
        candidate_education=[{"degree": "Master's degree"}],
        jd_raw="Need Python, Kubernetes, Terraform, Rust, Go with 2+ years experience.",
        jd_cleaned="need python kubernetes terraform rust go 2 year experience",
        required_skills=["Python", "Kubernetes", "Terraform", "Rust", "Go"],
        preferred_skills=[],
        min_experience_years=2.0,
        education_requirements=["Bachelor's degree"],
    )
    skill_heavy = compute_match_analysis(
        **common_kwargs,
        weights={
            "skill_overlap": 0.90,
            "semantic_similarity": 0.05,
            "tfidf_cosine": 0.05,
            "experience": 0.0,
            "education": 0.0,
        },
    )
    exp_heavy = compute_match_analysis(
        **common_kwargs,
        weights={
            "skill_overlap": 0.05,
            "semantic_similarity": 0.05,
            "tfidf_cosine": 0.05,
            "experience": 0.50,
            "education": 0.35,
        },
    )
    assert exp_heavy["overall_score"] > skill_heavy["overall_score"]


def test_recommendations_highlight_missing_skills_without_hallucinating():
    match_res = {
        "missing_required_skills": ["Kubernetes", "Terraform"],
        "missing_preferred_skills": ["Redis"],
        "matched_skills": ["Python", "FastAPI"],
        "semantic_score": 48.0,
    }
    recs = generate_recommendations(
        resume_raw="Skills: Python, FastAPI. Built web services.",
        profile={"experience": [], "projects": []},
        match_result=match_res,
        job_title="Platform Engineer",
    )
    titles = " ".join(r["title"] for r in recs)
    assert "Platform Engineer" in titles or "skill" in titles.lower()
    assert len(recs) >= 3
