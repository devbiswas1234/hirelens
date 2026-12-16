from datetime import datetime
import re
from typing import Any, Dict, List, Optional

from app.services.nlp_preprocessor import get_spacy_model, normalize_whitespace
from app.services.skill_extractor import extract_skills

EMAIL_REGEX = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
PHONE_REGEX = re.compile(
    r"(?<!\d)(?:\+?\d{1,3}[\s.-]?)?(?:\(\d{2,4}\)|\d{2,4})[\s.-]?\d{3,4}[\s.-]?\d{3,4}(?!\d)"
)

SECTION_HEADERS = {
    "summary": {"summary", "profile", "objective", "about", "professional summary"},
    "education": {"education", "academic background", "academics", "qualifications"},
    "experience": {"experience", "work experience", "employment", "professional experience", "work history"},
    "skills": {"skills", "technical skills", "core competencies", "technologies", "expertise"},
    "projects": {"projects", "key projects", "selected projects", "personal projects"},
    "certifications": {"certifications", "certificates", "licenses", "licenses & certifications"},
}

DEGREE_KEYWORDS = re.compile(
    r"\b(ph\.?d|doctorate|master(?:'s)?|m\.?sc|m\.?s\.?|m\.?tech|mba|bachelor(?:'s)?|b\.?sc|b\.?s\.?|b\.?tech|b\.?e\.?|associate|diploma)\b",
    re.IGNORECASE,
)
YEAR_RANGE_REGEX = re.compile(
    r"\b((?:19|20)\d{2})\s*[-–—to]+\s*((?:19|20)\d{2}|present|current|now)\b",
    re.IGNORECASE,
)
EXPLICIT_YEARS_REGEX = re.compile(
    r"\b(\d+(?:\.\d+)?)\s*\+?\s*(?:years?|yrs?)\s+(?:of\s+)?(?:experience|industry|software|engineering|professional)\b",
    re.IGNORECASE,
)
CERT_PATTERNS = re.compile(
    r"\b(aws certified|google cloud|azure|pmp|scrum master|ckad|cka|tensorflow developer|oracle certified|cisco|comptia|coursera|deeplearning\.ai)\b",
    re.IGNORECASE,
)


def _split_sections(lines: List[str]) -> Dict[str, List[str]]:
    sections: Dict[str, List[str]] = {"header": []}
    current = "header"

    for line in lines:
        cleaned_header = re.sub(r"[:\-_]+$", "", line.strip()).lower()
        matched_section = None
        if len(cleaned_header.split()) <= 4:
            for key, aliases in SECTION_HEADERS.items():
                if cleaned_header in aliases:
                    matched_section = key
                    break
        if matched_section:
            current = matched_section
            sections.setdefault(current, [])
        else:
            sections.setdefault(current, []).append(line)

    return sections


def _extract_name(lines: List[str], email: Optional[str]) -> Optional[str]:
    top_lines = lines[:8]
    for line in top_lines:
        if EMAIL_REGEX.search(line) or PHONE_REGEX.search(line) or "http" in line.lower() or "linkedin" in line.lower():
            continue
        cleaned = re.sub(r"[^A-Za-z\s\.'-]", "", line).strip()
        words = cleaned.split()
        if 2 <= len(words) <= 4 and all(w[0].isupper() for w in words if len(w) > 1):
            lower_line = cleaned.lower()
            if not any(h in lower_line for h in ("resume", "curriculum", "vitae", "engineer", "developer", "summary", "profile")):
                return cleaned

    nlp = get_spacy_model()
    doc = nlp("\n".join(top_lines))
    for ent in doc.ents:
        if ent.label_ == "PERSON":
            candidate = ent.text.strip()
            if 2 <= len(candidate.split()) <= 4 and "@" not in candidate:
                return candidate

    return None


def _extract_phone(text: str) -> Optional[str]:
    for match in PHONE_REGEX.finditer(text):
        candidate = match.group(0).strip()
        digits = re.sub(r"\D", "", candidate)
        # Reject 8-digit year-like spans (e.g., 2020-2024)
        if 9 <= len(digits) <= 15:
            return candidate
    return None


def _extract_education(sections: Dict[str, List[str]], all_lines: List[str]) -> List[Dict[str, Any]]:
    source_lines = sections.get("education") or [ln for ln in all_lines if DEGREE_KEYWORDS.search(ln)]
    entries: List[Dict[str, Any]] = []
    seen = set()

    for line in source_lines:
        if len(line) < 4:
            continue
        if DEGREE_KEYWORDS.search(line) or any(
            k in line.lower() for k in ("university", "institute", "college", "school", "polytechnic")
        ):
            year_match = re.search(r"\b(19|20)\d{2}\b", line)
            norm = line.strip()
            if norm not in seen:
                seen.add(norm)
                entries.append(
                    {
                        "degree": norm,
                        "year": year_match.group(0) if year_match else None,
                    }
                )
    return entries[:6]


def _extract_experience(
    sections: Dict[str, List[str]], full_text: str
) -> tuple[List[Dict[str, Any]], Optional[float]]:
    exp_lines = sections.get("experience", [])
    entries: List[Dict[str, Any]] = []
    current_entry: Optional[Dict[str, Any]] = None

    for line in exp_lines:
        date_match = YEAR_RANGE_REGEX.search(line)
        is_bullet = line.lstrip().startswith(("-", "*"))
        if date_match or (not is_bullet and len(line.split()) <= 12 and ("|" in line or " at " in line.lower() or "," in line)):
            if current_entry:
                entries.append(current_entry)
            current_entry = {
                "headline": line,
                "duration": date_match.group(0) if date_match else None,
                "highlights": [],
            }
        elif current_entry is not None:
            current_entry["highlights"].append(line.lstrip("-* ").strip())
        else:
            current_entry = {
                "headline": line[:90],
                "duration": None,
                "highlights": [line],
            }

    if current_entry:
        entries.append(current_entry)

    # Calculate experience years conservatively from explicit statement or experience date spans
    explicit_matches = [float(m.group(1)) for m in EXPLICIT_YEARS_REGEX.finditer(full_text)]
    if explicit_matches:
        return entries[:8], round(max(explicit_matches), 1)

    current_year = datetime.now().year
    span_years: List[float] = []
    for line in exp_lines:
        for m in YEAR_RANGE_REGEX.finditer(line):
            start_yr = int(m.group(1))
            end_raw = m.group(2).lower()
            end_yr = current_year if end_raw in {"present", "current", "now"} else int(end_raw)
            if 1980 <= start_yr <= end_yr <= current_year + 1:
                span_years.append(max(0.5, float(end_yr - start_yr)))

    total_years = round(min(40.0, sum(span_years)), 1) if span_years else None
    return entries[:8], total_years


def _extract_projects(sections: Dict[str, List[str]]) -> List[str]:
    proj_lines = sections.get("projects", [])
    projects: List[str] = []
    for line in proj_lines:
        cleaned = line.lstrip("-* ").strip()
        if len(cleaned) >= 8:
            projects.append(cleaned)
    return projects[:10]


def _extract_certifications(sections: Dict[str, List[str]], all_lines: List[str]) -> List[str]:
    cert_lines = sections.get("certifications", [])
    if not cert_lines:
        cert_lines = [ln for ln in all_lines if CERT_PATTERNS.search(ln)]
    certs: List[str] = []
    seen = set()
    for line in cert_lines:
        cleaned = line.lstrip("-* ").strip()
        if len(cleaned) >= 4 and cleaned not in seen:
            seen.add(cleaned)
            certs.append(cleaned)
    return certs[:10]


def extract_candidate_profile(raw_text: str) -> Dict[str, Any]:
    """Extract structured candidate metadata from resume text without fabricating missing values."""
    normalized = normalize_whitespace(raw_text)
    lines = [line.strip() for line in normalized.split("\n") if line.strip()]
    sections = _split_sections(lines)

    email_match = EMAIL_REGEX.search(normalized)
    email = email_match.group(0) if email_match else None
    phone = _extract_phone(normalized)
    candidate_name = _extract_name(lines, email)

    education = _extract_education(sections, lines)
    experience, experience_years = _extract_experience(sections, normalized)
    projects = _extract_projects(sections)
    certifications = _extract_certifications(sections, lines)
    skills_result = extract_skills(normalized)

    unavailable_fields: List[str] = []
    if not candidate_name:
        unavailable_fields.append("candidate_name")
    if not email:
        unavailable_fields.append("email")
    if not phone:
        unavailable_fields.append("phone")
    if not education:
        unavailable_fields.append("education")
    if not experience:
        unavailable_fields.append("experience")
    if experience_years is None:
        unavailable_fields.append("experience_years")
    if not skills_result["technical_skills"]:
        unavailable_fields.append("technical_skills")
    if not skills_result["soft_skills"]:
        unavailable_fields.append("soft_skills")
    if not projects:
        unavailable_fields.append("projects")
    if not certifications:
        unavailable_fields.append("certifications")

    return {
        "candidate_name": candidate_name,
        "email": email,
        "phone": phone,
        "education": education,
        "experience": experience,
        "experience_years": experience_years,
        "technical_skills": skills_result["technical_skills"],
        "soft_skills": skills_result["soft_skills"],
        "categorized_skills": skills_result["categorized_skills"],
        "projects": projects,
        "certifications": certifications,
        "unavailable_fields": unavailable_fields,
    }
