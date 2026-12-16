"""Generate realistic sample PDF and DOCX resumes for testing HireLens."""
from pathlib import Path

from docx import Document
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

OUT_DIR = Path(__file__).resolve().parent / "resumes"
OUT_DIR.mkdir(parents=True, exist_ok=True)


RESUMES = {
    "candidate_ml_engineer.pdf": [
        "Priya Nair",
        "priya.nair@example.com | +1 (415) 555-0148 | San Francisco, CA",
        "",
        "SUMMARY",
        "Senior Machine Learning & NLP Engineer with 5+ years of experience building production FastAPI microservices, semantic search pipelines, and transformer-based text classifiers.",
        "",
        "SKILLS",
        "Languages: Python, SQL, Bash",
        "AI & NLP: PyTorch, Scikit-learn, spaCy, NLTK, Sentence Transformers, Hugging Face, RAG, TF-IDF, Pandas, NumPy",
        "Backend & Data: FastAPI, REST APIs, Pydantic, PostgreSQL, SQLAlchemy, Redis, Vector Databases",
        "Cloud & DevOps: Docker, AWS, CI/CD, Git, Pytest",
        "Soft Skills: Communication, Leadership, Mentoring, Problem Solving",
        "",
        "WORK EXPERIENCE",
        "Senior ML Engineer | ClearText AI (2022 - Present)",
        "- Built FastAPI semantic document matching microservices serving 120,000+ requests/day using Sentence Transformers and PostgreSQL.",
        "- Reduced inference latency by 38% via batched ONNX embeddings and Redis caching.",
        "- Mentored 3 junior engineers and authored automated Pytest regression suites.",
        "",
        "Data Scientist | PulseMetrics (2020 - 2022)",
        "- Implemented NLTK and spaCy named-entity extraction and TF-IDF ranking pipelines in Python.",
        "- Containerized model training workflows with Docker and AWS S3.",
        "",
        "PROJECTS",
        "- Semantic Candidate Search: Built a RAG retrieval prototype using FAISS, PyTorch, and FastAPI.",
        "",
        "EDUCATION",
        "Master of Science in Computer Science, University of Washington (2020)",
        "",
        "CERTIFICATIONS",
        "AWS Certified Machine Learning - Specialty",
    ],
    "candidate_fullstack_dev.docx": [
        "Daniel Cho",
        "daniel.cho@example.com | +1 (206) 555-0192 | Seattle, WA",
        "",
        "SUMMARY",
        "Full-Stack Software Engineer with 3.5 years of experience delivering React, TypeScript, and Python FastAPI applications backed by PostgreSQL.",
        "",
        "TECHNICAL SKILLS",
        "Python, JavaScript, TypeScript, React, Tailwind CSS, Vite, Framer Motion, HTML5, CSS3, FastAPI, REST APIs, PostgreSQL, SQLAlchemy, Docker, Git, Pytest",
        "Soft Skills: Teamwork, Communication, Agile",
        "",
        "WORK EXPERIENCE",
        "Software Engineer | Harborline Tech (2022 - Present)",
        "- Developed React + Tailwind CSS analytics dashboards and FastAPI backend services.",
        "- Designed PostgreSQL schemas with SQLAlchemy and improved query throughput by 45%.",
        "- Automated CI/CD builds with GitHub Actions and Docker.",
        "",
        "Junior Developer | Northwind Studio (2021 - 2022)",
        "- Built responsive UI components in React and TypeScript with Jest unit tests.",
        "",
        "PROJECTS",
        "- OpsBoard Analytics: Built a full-stack telemetry dashboard with React, Vite, FastAPI, and PostgreSQL.",
        "",
        "EDUCATION",
        "Bachelor of Science in Software Engineering, Oregon State University (2021)",
    ],
    "candidate_junior_analyst.pdf": [
        "Elena Morales",
        "elena.morales@example.com | +1 (512) 555-0163 | Austin, TX",
        "",
        "SUMMARY",
        "Data Analyst with 1.5 years of experience analyzing business datasets in Python, SQL, and Pandas.",
        "",
        "SKILLS",
        "Python, SQL, Pandas, NumPy, Data Visualization, Scikit-learn, Git, Communication, Problem Solving",
        "",
        "WORK EXPERIENCE",
        "Junior Data Analyst | Oakridge Retail (2024 - Present)",
        "- Cleaned and analyzed 500,000+ customer feedback records using Python, Pandas, and SQL.",
        "- Created executive KPI dashboards and presented weekly insights to stakeholders.",
        "",
        "PROJECTS",
        "- Churn Prediction Baseline: Trained logistic regression and XGBoost models with Scikit-learn.",
        "",
        "EDUCATION",
        "Bachelor of Science in Statistics, University of Texas at Austin (2023)",
    ],
}


def write_pdf(path: Path, lines: list[str]) -> None:
    doc = SimpleDocTemplate(str(path), pagesize=letter)
    styles = getSampleStyleSheet()
    story = []
    for line in lines:
        if not line:
            story.append(Spacer(1, 8))
        else:
            story.append(Paragraph(line, styles["BodyText"]))
    doc.build(story)


def write_docx(path: Path, lines: list[str]) -> None:
    doc = Document()
    for line in lines:
        doc.add_paragraph(line)
    doc.save(str(path))


def main() -> None:
    for filename, lines in RESUMES.items():
        target = OUT_DIR / filename
        if filename.endswith(".pdf"):
            write_pdf(target, lines)
        elif filename.endswith(".docx"):
            write_docx(target, lines)
        print(f"Generated {target}")


if __name__ == "__main__":
    main()
