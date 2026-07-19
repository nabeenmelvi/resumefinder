"""
ats/duplicate_detector.py
Detects duplicate resumes using (a) exact file hashing and (b) cosine
similarity of TF-IDF vectors over resume text, for near-duplicates
(e.g. same resume re-exported or lightly edited).
"""

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

import config


def find_exact_duplicate(file_hash: str, existing_hashes: dict):
    """existing_hashes: {resume_id: file_hash}. Returns resume_id or None."""
    for resume_id, h in existing_hashes.items():
        if h == file_hash:
            return resume_id
    return None


def find_near_duplicate(new_text: str, existing_texts: dict, threshold: float = None):
    """
    existing_texts: {resume_id: raw_text}
    Returns (resume_id, similarity) for the closest match above threshold,
    or (None, 0.0) if none found.
    """
    threshold = threshold or config.DUPLICATE_SIMILARITY_THRESHOLD
    if not existing_texts:
        return None, 0.0

    ids = list(existing_texts.keys())
    corpus = [new_text] + [existing_texts[i] for i in ids]

    vectorizer = TfidfVectorizer(max_features=config.TFIDF_MAX_FEATURES, stop_words="english")
    try:
        tfidf = vectorizer.fit_transform(corpus)
    except ValueError:
        return None, 0.0

    sims = cosine_similarity(tfidf[0:1], tfidf[1:])[0]
    best_idx = sims.argmax()
    best_score = float(sims[best_idx])

    if best_score >= threshold:
        return ids[best_idx], round(best_score, 4)
    return None, round(best_score, 4)
