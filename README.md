# HireLens – AI Resume Intelligence Platform

HireLens is a full-stack recruitment intelligence and resume matching platform built with **React + Vite + Tailwind CSS**, **FastAPI**, **PostgreSQL / SQLAlchemy**, **NLTK**, **spaCy**, **Scikit-learn**, and **Sentence Transformers**.

## Key Capabilities

- **Resume Upload & Document Parsing:** Drag-and-drop PDF (PyMuPDF) and DOCX (python-docx) ingestion with file extension, size, and magic-byte validation.
- **Structured Entity & Skill Extraction:** Extracts candidate name, email, phone, education, work experience, parsed years of experience, projects, certifications, and categorized technical & soft skills without fabricating missing fields.
- **Job Description Analyzer:** Separates required vs. preferred skills, technical vs. non-technical requirements, minimum years of experience, and education mentions.
- **Explainable 5-Signal Matching Engine:** Combines configurable weights across:
  1. **Skill Overlap** (weighted required vs. preferred coverage)
  2. **Semantic Similarity** (Sentence Transformers `all-MiniLM-L6-v2` embeddings)
  3. **TF-IDF Cosine Similarity** (NLTK + spaCy preprocessed unigram/bigram vectors with top overlapping terms)
  4. **Experience Alignment**
  5. **Education Tier Alignment**
- **Missing Skills & Grounded Recommendations:** Identifies missing required/preferred skills, unbacked skill claims, and quantifiable-metric gaps without inventing experience.
- **Multi-Candidate Comparison & Ranking:** Ranks multiple candidates against one job description as transparent decision support.
- **Analytics Dashboard & Report Exports:** Live Recharts metrics plus downloadable PDF match reports, CSV candidate comparisons, and CSV skill summaries.

## Project Structure

```text
hirelens/
├── .env.example
├── README.md
├── backend/
│   ├── requirements.txt
│   ├── app/
│   │   ├── main.py
│   │   ├── core/          # config, SQLAlchemy database, bcrypt + JWT security
│   │   ├── models/        # Users, Resumes, CandidateProfiles, JobDescriptions, Skills, Analyses, Comparisons
│   │   ├── schemas/       # Pydantic request/response models
│   │   ├── services/      # Document parser, NLP preprocessor, extractors, matching engine, reports
│   │   └── routers/       # REST API endpoints
│   └── tests/             # Pytest unit & integration tests
├── frontend/              # React + Vite + Tailwind + Framer Motion + Recharts
└── sample_data/           # Sample PDF/DOCX resumes and job descriptions
```

## Prerequisites

- Python 3.11+ (tested on Python 3.14)
- Node.js 20+ and npm
- PostgreSQL 15+ (e.g., PostgreSQL 18)

## Setup & Installation

### 1. Environment Configuration

Copy `.env.example` to `.env` inside `hirelens/`:

```bash
cp .env.example .env
```

Update `DATABASE_URL` to point to your PostgreSQL database (for example `postgresql+psycopg2://postgres:postgres@localhost:5432/hirelens`) and set a strong `JWT_SECRET_KEY`.

Create the PostgreSQL database if it does not already exist:

```sql
CREATE DATABASE hirelens;
```

### 2. Backend Setup

```bash
cd hirelens/backend
pip install -r requirements.txt
python -m spacy download en_core_web_sm
python -m nltk.downloader punkt_tab stopwords
```

Start the FastAPI server:

```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Interactive API documentation is available at `http://127.0.0.1:8000/docs`.

### 3. Frontend Setup

```bash
cd hirelens/frontend
npm install
npm run dev
```

Open `http://localhost:5173` in your browser. Vite proxies `/api/*` requests directly to `http://127.0.0.1:8000`.

### 4. Generate Sample Resumes (Optional)

```bash
python hirelens/sample_data/generate_samples.py
```

This writes ready-to-upload sample `.pdf` and `.docx` resumes into `hirelens/sample_data/resumes/`.

## Running Automated Tests

```bash
cd hirelens/backend
pytest -v
```

Tests verify skill extraction, non-fabricating profile extraction, job description parsing, TF-IDF + SBERT matching & weight sensitivity, and end-to-end API workflows (registration, PDF/DOCX upload, JD analysis, matching, candidate comparison, analytics, and PDF/CSV exports).
