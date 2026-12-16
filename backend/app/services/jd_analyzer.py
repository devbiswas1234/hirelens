import re
from typing import Any, Dict, List, Optional

from app.services.nlp_preprocessor import normalize_whitespace, preprocess_for_matching
from app.services.skill_extractor import extract_skills

PREFERRED_SECTION_HINTS = (
    "preferred",
    "nice to have",
    "nice-to-have",
    "bonus",
    "plus",
    "desirable",
    "optional",
    "good to have",
)
REQUIRED_SECTION_HINTS = (
    "required",
    "requirements",
    "must have",
    "must-have",
    "qualifications",
    "what you bring",
    "core skills",
    "minimum",
)
EXPERIENCE_REQ_REGEX = re.compile(
    r"\b(\d+(?:\.\d+)?)\s*(?:\+|plus)?\s*(?:-\s*\d+\s*)?(?:years?|yrs?)\s+(?:of\s+)?(?:experience|relevant|industry|work|software|engineering)?",
    re.IGNORECASE,
)
EDUCATION_REQ_REGEX = re.compile(
    r"\b(ph\.?d|doctorate|master(?:'s)?|m\.?sc|m\.?s\.?|mba|bachelor(?:'s)?|b\.?sc|b\.?s\.?|b\.?tech|degree in [A-Za-z &/]+)\b",
    re.IGNORECASE,
)


def analyze_job_description(raw_text: str) -> Dict[str, Any]:
    """Extract required/preferred skills, experience, education, and tech vs non-tech requirements."""
    normalized = normalize_whitespace(raw_text)
    cleaned = preprocess_for_matching(normalized)
    # Split into lines and sentence-level clauses so single-paragraph JDs also separate Required vs Preferred
    raw_lines = [ln.strip() for ln in normalized.split("\n") if ln.strip()]
    lines: List[str] = []
    for ln in raw_lines:
        parts = re.split(r"(?i)(?=(?:preferred|nice to have|nice-to-have|required qualifications|requirements)\s*:)", ln)
        lines.extend(p.strip() for p in parts if p.strip())

    required_lines: List[str] = []
    preferred_lines: List[str] = []
    mode = "required"

    for line in lines:
        low = line.lower()
        if any(hint in low for hint in PREFERRED_SECTION_HINTS) and (
            len(line.split()) <= 12 or re.match(r"^(preferred|nice to have|nice-to-have|bonus)\b", low)
        ):
            mode = "preferred"
            preferred_lines.append(line)
            continue
        if any(hint in low for hint in REQUIRED_SECTION_HINTS) and (
            len(line.split()) <= 12 or re.match(r"^(required|requirements|must have)\b", low)
        ):
            mode = "required"
            required_lines.append(line)
            continue

        if mode == "preferred" or any(hint in low for hint in PREFERRED_SECTION_HINTS):
            preferred_lines.append(line)
        else:
            required_lines.append(line)

    all_extracted = extract_skills(normalized)
    req_extracted = extract_skills("\n".join(required_lines)) if required_lines else all_extracted
    pref_extracted = extract_skills("\n".join(preferred_lines)) if preferred_lines else {"all_skills": []}

    required_skills = sorted(set(req_extracted["all_skills"]))
    preferred_skills = sorted(set(pref_extracted["all_skills"]) - set(required_skills))

    if not required_skills and all_extracted["all_skills"]:
        required_skills = sorted(all_extracted["all_skills"])

    technical_requirements = sorted(all_extracted["technical_skills"])
    non_technical_requirements = sorted(all_extracted["soft_skills"])

    exp_matches = [float(m.group(1)) for m in EXPERIENCE_REQ_REGEX.finditer(normalized)]
    min_experience_years: Optional[float] = min(exp_matches) if exp_matches else None

    edu_reqs: List[str] = []
    seen_edu = set()
    for line in lines:
        if EDUCATION_REQ_REGEX.search(line):
            cleaned_edu = line.lstrip("-* ").strip()
            if cleaned_edu not in seen_edu:
                seen_edu.add(cleaned_edu)
                edu_reqs.append(cleaned_edu)

    return {
        "cleaned_text": cleaned,
        "required_skills": required_skills,
        "preferred_skills": preferred_skills,
        "technical_requirements": technical_requirements,
        "non_technical_requirements": non_technical_requirements,
        "min_experience_years": min_experience_years,
        "education_requirements": edu_reqs[:6],
        "categorized_skills": all_extracted["categorized_skills"],
    }
