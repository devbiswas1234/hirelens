import io
from docx import Document
from reportlab.lib.pagesizes import letter
from reportlab.platypus import Paragraph, SimpleDocTemplate
from reportlab.lib.styles import getSampleStyleSheet


def _make_pdf_bytes(lines: list[str]) -> bytes:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=letter)
    styles = getSampleStyleSheet()
    doc.build([Paragraph(line, styles["BodyText"]) for line in lines])
    return buf.getvalue()


def _make_docx_bytes(lines: list[str]) -> bytes:
    buf = io.BytesIO()
    doc = Document()
    for line in lines:
        doc.add_paragraph(line)
    doc.save(buf)
    return buf.getvalue()


def test_end_to_end_user_resume_job_match_compare_export(client):
    # 1. Health check
    health = client.get("/api/health")
    assert health.status_code == 200
    assert health.json()["status"] == "ok"

    # 2. Register & authenticate
    reg = client.post(
        "/api/auth/register",
        json={
            "full_name": "Jordan Lee",
            "email": "jordan.lee@example.com",
            "password": "securepassword123",
            "organization": "HireLens QA",
        },
    )
    assert reg.status_code == 201, reg.text
    token = reg.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 3. Upload PDF resume and DOCX resume
    pdf_bytes = _make_pdf_bytes(
        [
            "Priya Nair",
            "priya.nair@example.com",
            "SUMMARY: Senior AI Engineer with 5+ years of experience.",
            "SKILLS: Python, FastAPI, PostgreSQL, PyTorch, NLP, Sentence Transformers, Docker",
            "WORK EXPERIENCE: ClearText AI (2021 - Present) - Built FastAPI NLP services reducing latency by 35%.",
            "EDUCATION: Master of Science in Computer Science (2020)",
        ]
    )
    docx_bytes = _make_docx_bytes(
        [
            "Alex Morgan",
            "alex.morgan@example.com",
            "SUMMARY: Junior Web Developer with 1 year of experience.",
            "SKILLS: HTML5, CSS3, JavaScript, React",
            "EDUCATION: Bachelor of Science in Information Systems (2024)",
        ]
    )

    up1 = client.post(
        "/api/resumes/upload",
        headers=headers,
        files={"file": ("priya_ml.pdf", pdf_bytes, "application/pdf")},
    )
    assert up1.status_code == 201, up1.text
    r1_id = up1.json()["id"]
    assert up1.json()["profile"]["candidate_name"] == "Priya Nair"

    up2 = client.post(
        "/api/resumes/upload",
        headers=headers,
        files={
            "file": (
                "alex_jr.docx",
                docx_bytes,
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
    )
    assert up2.status_code == 201, up2.text
    r2_id = up2.json()["id"]

    # Reject invalid extension
    bad_up = client.post(
        "/api/resumes/upload",
        headers=headers,
        files={"file": ("bad.txt", b"plain text resume", "text/plain")},
    )
    assert bad_up.status_code == 400

    # 4. Analyze Job Description
    jd_resp = client.post(
        "/api/jobs/analyze",
        headers=headers,
        json={
            "title": "Senior AI & FastAPI Engineer",
            "company": "Northstar",
            "raw_text": (
                "Required Qualifications: 4+ years of experience, Bachelor's degree in CS. "
                "Skills: Python, FastAPI, PostgreSQL, PyTorch, NLP, Sentence Transformers, Docker. "
                "Preferred: Kubernetes, Terraform."
            ),
        },
    )
    assert jd_resp.status_code == 201, jd_resp.text
    job_id = jd_resp.json()["id"]

    # 5. Run individual analysis
    analysis_resp = client.post(
        "/api/analyses/run",
        headers=headers,
        json={"resume_id": r1_id, "job_description_id": job_id},
    )
    assert analysis_resp.status_code == 201, analysis_resp.text
    analysis_data = analysis_resp.json()
    assert analysis_data["overall_score"] > 65.0
    assert "Python" in analysis_data["matched_skills"]
    assert "Kubernetes" in analysis_data["missing_preferred_skills"]

    # 6. Compare candidates
    comp_resp = client.post(
        "/api/comparisons",
        headers=headers,
        json={"job_description_id": job_id, "resume_ids": [r1_id, r2_id]},
    )
    assert comp_resp.status_code == 201, comp_resp.text
    ranked = comp_resp.json()["ranked_candidates"]
    assert len(ranked) == 2
    assert ranked[0]["resume_id"] == r1_id
    assert ranked[0]["overall_score"] > ranked[1]["overall_score"]

    # 7. Dashboard analytics & Report exports
    dash = client.get("/api/analytics/dashboard", headers=headers)
    assert dash.status_code == 200
    assert dash.json()["total_resumes"] == 2
    assert dash.json()["total_analyses"] >= 2

    pdf_dl = client.get(f"/api/reports/analysis/{analysis_data['id']}/pdf", headers=headers)
    assert pdf_dl.status_code == 200
    assert pdf_dl.content.startswith(b"%PDF")

    csv_dl = client.get(f"/api/reports/comparison/{comp_resp.json()['id']}/csv", headers=headers)
    assert csv_dl.status_code == 200
    assert "Priya Nair" in csv_dl.text

    skills_csv = client.get(f"/api/reports/resume/{r1_id}/skills.csv", headers=headers)
    assert skills_csv.status_code == 200
    assert "Python" in skills_csv.text
