import re
from typing import Dict, List, Tuple

from app.services.skill_dictionary import SkillEntry, skill_dictionary


def _compile_pattern(term: str) -> re.Pattern[str]:
    """Build a boundary-safe regex pattern supporting symbols like C++, C#, .NET, Node.js."""
    escaped = re.escape(term.lower())
    return re.compile(rf"(?<![a-z0-9_]){escaped}(?![a-z0-9_])", re.IGNORECASE)


def extract_skills(text: str) -> Dict[str, object]:
    """Extract categorized technical and soft skills from text using rule-based matching."""
    if not text or not text.strip():
        return {
            "technical_skills": [],
            "soft_skills": [],
            "all_skills": [],
            "categorized_skills": {},
            "entries": [],
        }

    technical_skills: List[str] = []
    soft_skills: List[str] = []
    categorized: Dict[str, List[str]] = {}
    matched_entries: List[SkillEntry] = []

    lowered = text.lower()
    for entry in skill_dictionary.all_entries():
        terms = [entry.canonical_name, *entry.aliases]
        if any(_compile_pattern(term).search(lowered) for term in terms):
            matched_entries.append(entry)
            categorized.setdefault(entry.category, []).append(entry.canonical_name)
            if entry.is_technical:
                technical_skills.append(entry.canonical_name)
            else:
                soft_skills.append(entry.canonical_name)

    return {
        "technical_skills": sorted(set(technical_skills)),
        "soft_skills": sorted(set(soft_skills)),
        "all_skills": sorted(set(technical_skills + soft_skills)),
        "categorized_skills": {k: sorted(set(v)) for k, v in categorized.items()},
        "entries": matched_entries,
    }


def extract_skill_mentions_with_positions(text: str) -> List[Tuple[str, int]]:
    """Return canonical skill names with their first character offset in text."""
    lowered = text.lower()
    found: List[Tuple[str, int]] = []
    for entry in skill_dictionary.all_entries():
        positions = []
        for term in [entry.canonical_name, *entry.aliases]:
            m = _compile_pattern(term).search(lowered)
            if m:
                positions.append(m.start())
        if positions:
            found.append((entry.canonical_name, min(positions)))
    found.sort(key=lambda item: item[1])
    return found
