from functools import lru_cache
import re
from typing import List

import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
import spacy

from app.core.config import get_settings


@lru_cache(maxsize=1)
def get_spacy_model():
    """Load and cache the configured spaCy model."""
    settings = get_settings()
    try:
        return spacy.load(settings.SPACY_MODEL_NAME)
    except OSError:
        return spacy.blank("en")


@lru_cache(maxsize=1)
def get_english_stopwords() -> set[str]:
    """Load NLTK English stopwords with a minimal fallback if corpus is absent."""
    try:
        return set(stopwords.words("english"))
    except LookupError:
        return {
            "a", "an", "and", "are", "as", "at", "be", "by", "for", "from",
            "has", "he", "in", "is", "it", "its", "of", "on", "that", "the",
            "to", "was", "were", "will", "with", "or", "this", "we", "you",
        }


def normalize_whitespace(text: str) -> str:
    """Clean excess horizontal spaces and normalize bullet characters while keeping lines."""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[•●▪◦◆►]+", " - ", text)
    lines = [re.sub(r"[ \t]+", " ", line).strip() for line in text.split("\n")]
    return "\n".join(line for line in lines if line)


def tokenize_text(text: str) -> List[str]:
    """Tokenize text using NLTK with regex fallback."""
    try:
        return word_tokenize(text)
    except LookupError:
        return re.findall(r"[A-Za-z0-9\+\.#\-]+", text)


def preprocess_for_matching(text: str) -> str:
    """Produce stopword-filtered, lemmatized text using NLTK + spaCy for TF-IDF & similarity."""
    cleaned = normalize_whitespace(text).lower()
    stop_words = get_english_stopwords()
    nlp = get_spacy_model()

    # Keep tech symbols like c++, c#, .net, node.js intact before spaCy lemmatization
    doc = nlp(cleaned[:100000])
    tokens: List[str] = []
    if doc.has_annotation("LEMMA"):
        for token in doc:
            raw = token.text.strip()
            lemma = token.lemma_.strip().lower()
            if not raw or token.is_space or token.is_punct:
                continue
            if raw in stop_words or lemma in stop_words:
                continue
            if len(lemma) < 2 and lemma not in {"r", "c"}:
                continue
            tokens.append(lemma)
    else:
        for tok in tokenize_text(cleaned):
            tok = tok.strip(".,;:!?()[]{}\"'")
            if tok and tok not in stop_words and (len(tok) >= 2 or tok in {"r", "c"}):
                tokens.append(tok)

    return " ".join(tokens)
