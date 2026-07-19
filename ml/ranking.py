"""
ml/ranking.py
Ranks candidates for a job description using a blend of:
  - the structured ATS final_score (from ats/matching_engine.py)
  - semantic similarity via Sentence-Transformers embeddings
    (falls back to TF-IDF cosine similarity if the model can't be
    loaded, e.g. no internet access to download weights)

This blended score is what feeds the recommendation engine and the
ranking table on the dashboard.
"""

import logging
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

import config

logger = logging.getLogger(__name__)

_EMBEDDER = None
_EMBEDDER_LOAD_FAILED = False


def _get_embedder():
    global _EMBEDDER, _EMBEDDER_LOAD_FAILED
    if _EMBEDDER is None and not _EMBEDDER_LOAD_FAILED:
        try:
            from sentence_transformers import SentenceTransformer
            _EMBEDDER = SentenceTransformer(config.SENTENCE_TRANSFORMER_MODEL)
        except Exception:
            logger.warning(
                "Could not load SentenceTransformer('%s'); falling back to "
                "TF-IDF similarity for ranking. This typically happens with "
                "no internet access to download model weights.",
                config.SENTENCE_TRANSFORMER_MODEL,
            )
            _EMBEDDER_LOAD_FAILED = True
    return _EMBEDDER


def _tfidf_similarity_batch(jd_text: str, resume_texts: list) -> np.ndarray:
    vectorizer = TfidfVectorizer(max_features=config.TFIDF_MAX_FEATURES, stop_words="english")
    corpus = [jd_text] + resume_texts
    try:
        tfidf = vectorizer.fit_transform(corpus)
    except ValueError:
        return np.zeros(len(resume_texts))
    sims = cosine_similarity(tfidf[0:1], tfidf[1:])[0]
    return sims


def semantic_similarity_batch(jd_text: str, resume_texts: list) -> np.ndarray:
    """Returns an array of similarity scores in [0, 1], one per resume."""
    embedder = _get_embedder()
    if embedder is None:
        return _tfidf_similarity_batch(jd_text, resume_texts)

    jd_vec = embedder.encode([jd_text])
    resume_vecs = embedder.encode(resume_texts)
    sims = cosine_similarity(jd_vec, resume_vecs)[0]
    # embeddings can yield sims in [-1, 1]; clip to [0, 1] for display
    return np.clip(sims, 0, 1)


def rank_candidates(jd_text: str, candidates: list, ats_weight: float = 0.6) -> list:
    """
    candidates: list of dicts each with at least
        {'resume_id', 'raw_text', 'final_score' (0-100 ATS score)}
    Returns the same list, sorted descending by blended_score, with a
    'semantic_score' (0-100) and 'blended_score' (0-100) field added.
    """
    if not candidates:
        return []

    texts = [c.get("raw_text", "") for c in candidates]
    sims = semantic_similarity_batch(jd_text, texts)

    for c, sim in zip(candidates, sims):
        semantic_score = round(float(sim) * 100, 2)
        ats_score = float(c.get("final_score", 0.0))
        c["semantic_score"] = semantic_score
        c["blended_score"] = round(ats_score * ats_weight + semantic_score * (1 - ats_weight), 2)

    ranked = sorted(candidates, key=lambda c: c["blended_score"], reverse=True)
    for i, c in enumerate(ranked, start=1):
        c["rank"] = i
    return ranked
