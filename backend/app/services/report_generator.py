import csv
import io
from typing import Any, Dict

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from app.models.db_models import AnalysisResult, CandidateComparison, Resume


def generate_analysis_pdf_bytes(analysis: AnalysisResult) -> bytes:
    """Generate a formatted PDF analysis report using ReportLab."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=0.65 * inch,
        leftMargin=0.65 * inch,
        topMargin=0.65 * inch,
        bottomMargin=0.65 * inch,
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "HireLensTitle",
        parent=styles["Heading1"],
        fontSize=18,
        textColor=colors.HexColor("#0F172A"),
        spaceAfter=6,
    )
    h2_style = ParagraphStyle(
        "HireLensH2",
        parent=styles["Heading2"],
        fontSize=12,
        textColor=colors.HexColor("#312E81"),
        spaceBefore=12,
        spaceAfter=6,
    )
    body_style = ParagraphStyle(
        "HireLensBody",
        parent=styles["BodyText"],
        fontSize=9.5,
        leading=13,
        textColor=colors.HexColor("#1E293B"),
    )

    resume = analysis.resume
    profile = resume.profile if resume else None
    job = analysis.job_description

    cand_name = (profile.candidate_name if profile and profile.candidate_name else "Not detected")
    cand_email = (profile.email if profile and profile.email else "Not detected")
    cand_phone = (profile.phone if profile and profile.phone else "Not detected")
    exp_years = (
        f"{profile.experience_years} yrs"
        if profile and profile.experience_years is not None
        else "Not specified"
    )

    story = [
        Paragraph("HireLens – AI Resume Analysis Report", title_style),
        Paragraph(
            f"Generated for <b>{job.title if job else 'Target Role'}</b> | Source Resume: {resume.filename if resume else ''}",
            body_style,
        ),
        Spacer(1, 10),
        Paragraph("Candidate Summary", h2_style),
    ]

    summary_table = Table(
        [
            ["Candidate Name", cand_name, "Email", cand_email],
            ["Phone", cand_phone, "Parsed Experience", exp_years],
            ["Overall Match Score", f"{analysis.overall_score:.1f}%", "Analysis ID", f"#{analysis.id}"],
        ],
        colWidths=[1.4 * inch, 2.0 * inch, 1.4 * inch, 2.2 * inch],
    )
    summary_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#EEF2FF")),
                ("BACKGROUND", (2, 0), (2, -1), colors.HexColor("#EEF2FF")),
                ("TEXTCOLOR", (0, 0), (-1, -1), colors.HexColor("#0F172A")),
                ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                ("FONTNAME", (2, 0), (2, -1), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.append(summary_table)

    story.append(Paragraph("Score Breakdown", h2_style))
    weights = analysis.weights_used or {}
    breakdown_rows = [
        ["Dimension", "Score", "Weight"],
        ["Skill Overlap", f"{analysis.skill_overlap_score:.1f}%", f"{weights.get('skill_overlap', 0) * 100:.0f}%"],
        ["Semantic Similarity (SBERT)", f"{analysis.semantic_score:.1f}%", f"{weights.get('semantic_similarity', 0) * 100:.0f}%"],
        ["TF-IDF Cosine Similarity", f"{analysis.tfidf_score:.1f}%", f"{weights.get('tfidf_cosine', 0) * 100:.0f}%"],
        ["Experience Alignment", f"{analysis.experience_score:.1f}%", f"{weights.get('experience', 0) * 100:.0f}%"],
        ["Education Alignment", f"{analysis.education_score:.1f}%", f"{weights.get('education', 0) * 100:.0f}%"],
    ]
    breakdown_table = Table(breakdown_rows, colWidths=[3.4 * inch, 1.8 * inch, 1.8 * inch])
    breakdown_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E1B4B")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.append(breakdown_table)

    story.append(Paragraph("Skills Evaluation", h2_style))
    story.append(
        Paragraph(
            f"<b>Matched Skills:</b> {', '.join(analysis.matched_skills) or 'None detected'}",
            body_style,
        )
    )
    story.append(Spacer(1, 4))
    story.append(
        Paragraph(
            f"<b>Missing Required Skills:</b> {', '.join(analysis.missing_required_skills) or 'None'}",
            body_style,
        )
    )
    story.append(Spacer(1, 4))
    story.append(
        Paragraph(
            f"<b>Missing Preferred Skills:</b> {', '.join(analysis.missing_preferred_skills) or 'None'}",
            body_style,
        )
    )

    story.append(Paragraph("Actionable Improvement Recommendations", h2_style))
    for rec in analysis.recommendations or []:
        story.append(
            Paragraph(
                f"• <b>[{rec.get('priority', 'medium').upper()}] {rec.get('title', '')}:</b> {rec.get('detail', '')}",
                body_style,
            )
        )
        story.append(Spacer(1, 4))

    story.append(Spacer(1, 10))
    story.append(
        Paragraph(
            "<i>Disclaimer: HireLens scores reflect explainable NLP text and skill alignment (distinct from commercial ATS filters) and serve strictly as decision support.</i>",
            body_style,
        )
    )

    doc.build(story)
    return buffer.getvalue()


def generate_comparison_csv(comparison: CandidateComparison) -> str:
    """Generate a CSV export of ranked candidate comparison metrics."""
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(
        [
            "Rank",
            "Candidate Name",
            "Resume File",
            "Overall Match (%)",
            "Skill Overlap (%)",
            "Semantic Similarity (%)",
            "TF-IDF Cosine (%)",
            "Experience Score (%)",
            "Education Score (%)",
            "Parsed Experience (Years)",
            "Matched Skills",
            "Missing Required Skills",
        ]
    )
    for item in comparison.items:
        a = item.analysis
        r = item.resume
        p = r.profile if r else None
        writer.writerow(
            [
                item.rank_position,
                (p.candidate_name if p and p.candidate_name else "Unavailable"),
                r.filename if r else "",
                f"{a.overall_score:.2f}",
                f"{a.skill_overlap_score:.2f}",
                f"{a.semantic_score:.2f}",
                f"{a.tfidf_score:.2f}",
                f"{a.experience_score:.2f}",
                f"{a.education_score:.2f}",
                p.experience_years if p and p.experience_years is not None else "Unavailable",
                "; ".join(a.matched_skills),
                "; ".join(a.missing_required_skills),
            ]
        )
    return output.getvalue()


def generate_skill_summary_csv(resume: Resume) -> str:
    """Generate a CSV export of categorized skills extracted from a resume."""
    output = io.StringIO()
    writer = csv.writer(output)
    profile = resume.profile
    writer.writerow(["Candidate Name", "Resume File", "Skill", "Category", "Type"])
    cand_name = profile.candidate_name if profile and profile.candidate_name else "Unavailable"

    if profile and profile.categorized_skills:
        for category, skills in profile.categorized_skills.items():
            skill_type = "Soft Skill" if category == "Soft Skills" else "Technical Skill"
            for skill in skills:
                writer.writerow([cand_name, resume.filename, skill, category, skill_type])
    return output.getvalue()
