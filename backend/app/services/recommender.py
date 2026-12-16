import re
from typing import Any, Dict, List


QUANTIFIED_IMPACT_REGEX = re.compile(r"\b\d+(?:\.\d+)?%|\$\d+|\b\d+x\b|\b\d{2,}\+?\s*(?:users|requests|ms|seconds|hours|days|records)\b", re.IGNORECASE)


def generate_recommendations(
    resume_raw: str,
    profile: Dict[str, Any],
    match_result: Dict[str, Any],
    job_title: str,
) -> List[Dict[str, str]]:
    """Generate grounded, actionable resume improvements without fabricating qualifications."""
    recommendations: List[Dict[str, str]] = []

    missing_req: List[str] = match_result.get("missing_required_skills", [])
    missing_pref: List[str] = match_result.get("missing_preferred_skills", [])
    matched_skills: List[str] = match_result.get("matched_skills", [])

    if missing_req:
        top_missing = ", ".join(missing_req[:6])
        recommendations.append(
            {
                "category": "Missing Required Skills",
                "priority": "high",
                "title": f"Address core skill gaps for {job_title}",
                "detail": (
                    f"The job description lists {top_missing} as required, which were not found in your resume. "
                    "If you have hands-on experience with any of these tools, explicitly mention them in your "
                    "experience or project descriptions; otherwise prioritize upskilling in these areas."
                ),
            }
        )

    if missing_pref:
        recommendations.append(
            {
                "category": "Preferred Keywords",
                "priority": "medium",
                "title": "Consider highlighting preferred capabilities if applicable",
                "detail": (
                    f"Preferred skills not detected: {', '.join(missing_pref[:5])}. "
                    "Only add these if you have genuine project or production exposure."
                ),
            }
        )

    # Check if matched skills appear in experience/projects vs only a skills list
    exp_text = " ".join(
        str(item.get("headline", "")) + " " + " ".join(item.get("highlights", []))
        for item in profile.get("experience", [])
    ).lower()
    proj_text = " ".join(profile.get("projects", [])).lower()
    evidence_corpus = f"{exp_text} {proj_text}"

    unbacked_skills = [
        skill for skill in matched_skills if skill.lower() not in evidence_corpus
    ]
    if unbacked_skills and (exp_text.strip() or proj_text.strip()):
        recommendations.append(
            {
                "category": "Skill Evidence",
                "priority": "high",
                "title": "Back up listed skills with concrete project or role evidence",
                "detail": (
                    f"Skills such as {', '.join(unbacked_skills[:5])} appear in your summary/skills list "
                    "but are not directly referenced inside your work experience or project bullets. "
                    "Add specific tasks where you applied them."
                ),
            }
        )

    # Check for measurable outcomes in experience/project descriptions
    impact_hits = QUANTIFIED_IMPACT_REGEX.findall(resume_raw)
    if len(impact_hits) < 2:
        recommendations.append(
            {
                "category": "Impact & Metrics",
                "priority": "medium",
                "title": "Quantify outcomes in experience and project bullets",
                "detail": (
                    "Few measurable metrics (e.g., latency reduction %, dataset size, test coverage, or throughput) "
                    "were detected. Where accurate, add real figures from your work to strengthen clarity."
                ),
            }
        )

    # Check project section completeness
    projects = profile.get("projects", [])
    if not projects:
        recommendations.append(
            {
                "category": "Project Details",
                "priority": "medium",
                "title": "Include a dedicated Projects section if you have portfolio work",
                "detail": (
                    "No standalone Projects section was extracted. Adding 2–3 real projects with architecture, "
                    "tech stack, and outcomes improves semantic alignment with technical roles."
                ),
            }
        )
    elif any(len(p.split()) < 10 for p in projects):
        recommendations.append(
            {
                "category": "Project Descriptions",
                "priority": "low",
                "title": "Expand brief project descriptions with scope and tools used",
                "detail": (
                    "One or more project entries are very brief. Clarify the problem solved, your specific "
                    "contribution, and the technologies used."
                ),
            }
        )

    if match_result.get("semantic_score", 0) < 55.0:
        recommendations.append(
            {
                "category": "Role Alignment",
                "priority": "medium",
                "title": "Align terminology with the target role's domain language",
                "detail": (
                    "Semantic similarity between the full resume and job description is moderate/low. "
                    "Review your role summary and responsibilities to reflect authentic domain terminology "
                    "used in the target posting."
                ),
            }
        )

    if not recommendations:
        recommendations.append(
            {
                "category": "Profile Readiness",
                "priority": "low",
                "title": "Strong overall alignment detected",
                "detail": (
                    "Your resume demonstrates solid coverage of the stated skills and domain terminology. "
                    "Tailor your top summary toward the specific priorities of this team before applying."
                ),
            }
        )

    return recommendations
