from functools import lru_cache
import re
from typing import Any, Dict, List, Optional
import logging

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.core.config import get_settings
from app.models.db_models import DEFAULT_WEIGHTS
from app.services.nlp_preprocessor import preprocess_for_matching
from app.services.skill_dictionary import skill_dictionary

logger = logging.getLogger(__name__)

DEGREE_RANKS = {
    "phd": 4,
    "doctorate": 4,
    "master": 3,
    "m.sc": 3,
    "m.s": 3,
    "m.tech": 3,
    "mba": 3,
    "bachelor": 2,
    "b.sc": 2,
    "b.s": 2,
    "b.tech": 2,
    "b.e": 2,
    "associate": 1,
    "diploma": 1,
}


@lru_cache(maxsize=1)
def _load_sentence_transformer():
    """Lazily load and cache SentenceTransformer model, preferring local cache first."""
    settings = get_settings()
    try:
        from sentence_transformers import SentenceTransformer

        try:
            return SentenceTransformer(settings.EMBEDDING_MODEL_NAME, local_files_only=True)
        except Exception:
            return SentenceTransformer(settings.EMBEDDING_MODEL_NAME)
    except Exception as exc:  # pragma: no cover - fallback when offline/un-cached
        logger.warning("SentenceTransformer unavailable (%s); using fallback.", exc)
        return None


class TfidfCosineScorer:
    """Computes TF-IDF vectorization and cosine similarity between resume and JD."""

    @staticmethod
    def score(resume_cleaned: str, jd_cleaned: str) -> Dict[str, Any]:
        if not resume_cleaned.strip() or not jd_cleaned.strip():
            return {"score": 0.0, "top_shared_terms": []}

        vectorizer = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, min_df=1)
        matrix = vectorizer.fit_transform([resume_cleaned, jd_cleaned])
        sim = float(cosine_similarity(matrix[0:1], matrix[1:2])[0][0])

        # Identify highest-contributing overlapping terms for explainability
        feature_names = vectorizer.get_feature_names_out()
        r_vec = matrix[0].toarray()[0]
        j_vec = matrix[1].toarray()[0]
        contributions = r_vec * j_vec
        top_indices = np.argsort(contributions)[::-1][:8]
        top_terms = [
            str(feature_names[idx])
            for idx in top_indices
            if contributions[idx] > 0
        ]

        return {
            "score": round(max(0.0, min(100.0, sim * 100.0)), 2),
            "top_shared_terms": top_terms,
        }


class SemanticSimilarityScorer:
    """Computes dense embedding cosine similarity using Sentence Transformers."""

    @staticmethod
    def _chunk_text(text: str, max_words: int = 180) -> List[str]:
        words = text.split()
        if not words:
            return []
        if len(words) <= max_words:
            return [" ".join(words)]
        chunks = []
        step = max(60, max_words - 40)
        for i in range(0, len(words), step):
            chunk = " ".join(words[i : i + max_words])
            if chunk:
                chunks.append(chunk)
        return chunks[:12]

    @classmethod
    def score(cls, resume_raw: str, jd_raw: str, fallback_tfidf: float = 0.0) -> Dict[str, Any]:
        model = _load_sentence_transformer()
        if model is None:
            return {
                "score": round(fallback_tfidf, 2),
                "method": "tfidf_fallback_offline",
                "cosine_raw": round(fallback_tfidf / 100.0, 4),
            }

        resume_chunks = cls._chunk_text(resume_raw)
        jd_chunks = cls._chunk_text(jd_raw)
        if not resume_chunks or not jd_chunks:
            return {"score": 0.0, "method": "sentence_transformer", "cosine_raw": 0.0}

        r_emb = model.encode(resume_chunks, normalize_embeddings=True)
        j_emb = model.encode(jd_chunks, normalize_embeddings=True)

        r_mean = np.mean(r_emb, axis=0)
        j_mean = np.mean(j_emb, axis=0)
        r_norm = np.linalg.norm(r_mean)
        j_norm = np.linalg.norm(j_mean)
        if r_norm == 0 or j_norm == 0:
            return {"score": 0.0, "method": "sentence_transformer", "cosine_raw": 0.0}

        cos = float(np.dot(r_mean / r_norm, j_mean / j_norm))
        pct = round(max(0.0, min(100.0, cos * 100.0)), 2)
        return {
            "score": pct,
            "method": get_settings().EMBEDDING_MODEL_NAME,
            "cosine_raw": round(cos, 4),
        }


class SkillOverlapScorer:
    """Computes required and preferred skill overlap and learning recommendations."""

    @staticmethod
    def score(
        resume_skills: List[str],
        required_skills: List[str],
        preferred_skills: List[str],
    ) -> Dict[str, Any]:
        resume_set = set(resume_skills)
        req_set = set(required_skills)
        pref_set = set(preferred_skills)

        matched_req = sorted(resume_set & req_set)
        matched_pref = sorted(resume_set & pref_set)
        matched_all = sorted(set(matched_req + matched_pref))

        missing_req = sorted(req_set - resume_set)
        missing_pref = sorted(pref_set - resume_set)
        extra_resume = sorted(resume_set - (req_set | pref_set))

        req_ratio = (len(matched_req) / len(req_set)) if req_set else 1.0
        pref_ratio = (len(matched_pref) / len(pref_set)) if pref_set else 1.0

        if req_set and pref_set:
            combined_ratio = 0.78 * req_ratio + 0.22 * pref_ratio
        elif req_set:
            combined_ratio = req_ratio
        elif pref_set:
            combined_ratio = pref_ratio
        else:
            combined_ratio = 0.5

        learning_areas: List[str] = []
        for skill in missing_req + missing_pref:
            entry = skill_dictionary.get(skill)
            area = entry.learning_area if entry and entry.learning_area else skill
            if area not in learning_areas:
                learning_areas.append(area)

        return {
            "score": round(combined_ratio * 100.0, 2),
            "matched_skills": matched_all,
            "missing_required_skills": missing_req,
            "missing_preferred_skills": missing_pref,
            "extra_resume_skills": extra_resume,
            "recommended_learning_areas": learning_areas[:8],
            "required_coverage_pct": round(req_ratio * 100.0, 1),
        }


class ExperienceEducationScorer:
    """Evaluates candidate experience duration and education alignment."""

    @staticmethod
    def _max_degree_rank(lines: List[str]) -> int:
        highest = 0
        for line in lines:
            low = line.lower()
            for token, rank in DEGREE_RANKS.items():
                if re.search(rf"\b{re.escape(token)}", low):
                    highest = max(highest, rank)
        return highest

    @classmethod
    def score(
        cls,
        candidate_exp_years: Optional[float],
        required_exp_years: Optional[float],
        candidate_education: List[Dict[str, Any]],
        required_education: List[str],
    ) -> Dict[str, Any]:
        # Experience score
        if required_exp_years is None or required_exp_years <= 0:
            exp_score = 100.0 if (candidate_exp_years or 0) > 0 else 75.0
            exp_note = "No strict minimum years specified in job description."
        elif candidate_exp_years is None:
            exp_score = 35.0
            exp_note = f"Job asks for {required_exp_years}+ yrs; resume experience duration could not be parsed."
        elif candidate_exp_years >= required_exp_years:
            exp_score = 100.0
            exp_note = f"Candidate has ~{candidate_exp_years} yrs meeting {required_exp_years}+ yrs requirement."
        else:
            ratio = candidate_exp_years / required_exp_years
            exp_score = round(max(20.0, ratio * 100.0), 2)
            exp_note = f"Candidate shows ~{candidate_exp_years} yrs vs {required_exp_years}+ yrs requested."

        # Education score
        cand_edu_lines = [str(e.get("degree", "")) for e in candidate_education]
        cand_rank = cls._max_degree_rank(cand_edu_lines)
        req_rank = cls._max_degree_rank(required_education)

        if req_rank == 0:
            edu_score = 100.0 if cand_rank > 0 else 75.0
            edu_note = "No specific degree tier enforced in job description."
        elif cand_rank == 0:
            edu_score = 40.0
            edu_note = "Degree information was not detected in resume."
        elif cand_rank >= req_rank:
            edu_score = 100.0
            edu_note = "Candidate degree meets or exceeds job education requirement."
        else:
            edu_score = round((cand_rank / req_rank) * 100.0, 2)
            edu_note = "Candidate degree tier is below the preferred degree level."

        return {
            "experience_score": round(exp_score, 2),
            "education_score": round(edu_score, 2),
            "experience_note": exp_note,
            "education_note": edu_note,
        }


def normalize_weights(weights: Optional[Dict[str, float]]) -> Dict[str, float]:
    merged = dict(DEFAULT_WEIGHTS)
    if weights:
        for k in merged:
            if k in weights and weights[k] is not None:
                merged[k] = max(0.0, float(weights[k]))
    total = sum(merged.values())
    if total <= 0:
        return dict(DEFAULT_WEIGHTS)
    return {k: round(v / total, 4) for k, v in merged.items()}


def compute_match_analysis(
    resume_raw: str,
    resume_cleaned: str,
    resume_skills: List[str],
    candidate_exp_years: Optional[float],
    candidate_education: List[Dict[str, Any]],
    jd_raw: str,
    jd_cleaned: str,
    required_skills: List[str],
    preferred_skills: List[str],
    min_experience_years: Optional[float],
    education_requirements: List[str],
    weights: Optional[Dict[str, float]] = None,
) -> Dict[str, Any]:
    """Run all modular matching scorers and return explainable aggregate results."""
    w = normalize_weights(weights)

    r_clean = resume_cleaned or preprocess_for_matching(resume_raw)
    j_clean = jd_cleaned or preprocess_for_matching(jd_raw)

    tfidf_res = TfidfCosineScorer.score(r_clean, j_clean)
    semantic_res = SemanticSimilarityScorer.score(
        resume_raw, jd_raw, fallback_tfidf=tfidf_res["score"]
    )
    skill_res = SkillOverlapScorer.score(resume_skills, required_skills, preferred_skills)
    ee_res = ExperienceEducationScorer.score(
        candidate_exp_years,
        min_experience_years,
        candidate_education,
        education_requirements,
    )

    overall = (
        w["skill_overlap"] * skill_res["score"]
        + w["semantic_similarity"] * semantic_res["score"]
        + w["tfidf_cosine"] * tfidf_res["score"]
        + w["experience"] * ee_res["experience_score"]
        + w["education"] * ee_res["education_score"]
    )

    score_explanation = {
        "weights": w,
        "components": {
            "skill_overlap": {
                "raw_score": skill_res["score"],
                "weighted_contribution": round(w["skill_overlap"] * skill_res["score"], 2),
                "detail": f"{len(skill_res['matched_skills'])} matched skills; {skill_res['required_coverage_pct']}% of required skills covered.",
            },
            "semantic_similarity": {
                "raw_score": semantic_res["score"],
                "weighted_contribution": round(w["semantic_similarity"] * semantic_res["score"], 2),
                "model": semantic_res["method"],
                "cosine_raw": semantic_res["cosine_raw"],
            },
            "tfidf_cosine": {
                "raw_score": tfidf_res["score"],
                "weighted_contribution": round(w["tfidf_cosine"] * tfidf_res["score"], 2),
                "top_shared_terms": tfidf_res["top_shared_terms"],
            },
            "experience": {
                "raw_score": ee_res["experience_score"],
                "weighted_contribution": round(w["experience"] * ee_res["experience_score"], 2),
                "detail": ee_res["experience_note"],
            },
            "education": {
                "raw_score": ee_res["education_score"],
                "weighted_contribution": round(w["education"] * ee_res["education_score"], 2),
                "detail": ee_res["education_note"],
            },
        },
    }

    return {
        "overall_score": round(max(0.0, min(100.0, overall)), 2),
        "tfidf_score": tfidf_res["score"],
        "semantic_score": semantic_res["score"],
        "skill_overlap_score": skill_res["score"],
        "experience_score": ee_res["experience_score"],
        "education_score": ee_res["education_score"],
        "weights_used": w,
        "matched_skills": skill_res["matched_skills"],
        "missing_required_skills": skill_res["missing_required_skills"],
        "missing_preferred_skills": skill_res["missing_preferred_skills"],
        "extra_resume_skills": skill_res["extra_resume_skills"],
        "recommended_learning_areas": skill_res["recommended_learning_areas"],
        "score_explanation": score_explanation,
    }
