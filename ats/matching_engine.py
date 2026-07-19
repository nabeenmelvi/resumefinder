"""
ats/matching_engine.py
Core ATS scoring logic: compares a parsed resume against a parsed job
description and produces a weighted 0-100 compatibility score, plus
matching/missing skills and improvement suggestions.
"""

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

import config


def _skill_match(resume_skills: list, jd_skills: list):
    if not jd_skills:
        return 100.0, [], []
    resume_set = {s.lower().strip() for s in resume_skills}
    jd_set = {s.lower().strip() for s in jd_skills}
    matching = sorted(resume_set & jd_set)
    missing = sorted(jd_set - resume_set)
    score = 100.0 * len(matching) / len(jd_set)
    return round(score, 2), matching, missing


def _keyword_match(resume_text: str, jd_keywords: list):
    if not jd_keywords:
        return 100.0
    lower = resume_text.lower()
    hits = sum(1 for kw in jd_keywords if kw in lower)
    return round(100.0 * hits / len(jd_keywords), 2)


def _education_match(resume_education: list, required_education: str):
    if not required_education:
        return 100.0
    required_terms = [t.strip().lower() for t in required_education.split(",") if t.strip()]
    resume_blob = " ".join(resume_education).lower()
    hits = sum(1 for t in required_terms if t in resume_blob)
    return round(100.0 * hits / max(len(required_terms), 1), 2)


def _experience_match(resume_years: float, required_years: float):
    if required_years <= 0:
        return 100.0
    if resume_years >= required_years:
        return 100.0
    return round(100.0 * (resume_years / required_years), 2)


def _project_match(resume_projects: list, jd_keywords: list):
    if not jd_keywords:
        return 100.0 if resume_projects else 50.0
    blob = " ".join(resume_projects).lower()
    hits = sum(1 for kw in jd_keywords if kw in blob)
    base = 100.0 * hits / max(len(jd_keywords), 1)
    # small bonus just for having documented projects at all
    return round(min(100.0, base + (10 if resume_projects else 0)), 2)


def _certification_match(resume_certs: list, jd_skills: list):
    if not jd_skills:
        return 100.0 if resume_certs else 50.0
    blob = " ".join(resume_certs).lower()
    hits = sum(1 for s in jd_skills if s in blob)
    base = 100.0 * hits / max(len(jd_skills), 1)
    return round(min(100.0, base + (10 if resume_certs else 0)), 2)


def compute_ats_score(resume: dict, jd: dict) -> dict:
    """
    resume: dict with keys raw_text, skills, education, experience_years,
            projects, certifications  (as produced by resume_parser)
    jd:     dict with keys raw_text, required_skills, required_education,
            required_experience, keywords (as produced by jd_parser)
    """
    skill_score, matching_skills, missing_skills = _skill_match(
        resume.get("skills", []), jd.get("required_skills", [])
    )
    keyword_score = _keyword_match(resume.get("raw_text", ""), jd.get("keywords", []))
    education_score = _education_match(resume.get("education", []), jd.get("required_education", ""))
    experience_score = _experience_match(resume.get("experience_years", 0.0), jd.get("required_experience", 0.0))
    project_score = _project_match(resume.get("projects", []), jd.get("keywords", []))
    certification_score = _certification_match(resume.get("certifications", []), jd.get("required_skills", []))

    w = config.ATS_WEIGHTS
    final_score = round(
        skill_score * w["skill_match"]
        + keyword_score * w["keyword_match"]
        + education_score * w["education_match"]
        + experience_score * w["experience_match"]
        + project_score * w["project_match"]
        + certification_score * w["certification_match"],
        2,
    )

    suggestions = []
    if missing_skills:
        suggestions.append(f"Add or highlight these skills if you have them: {', '.join(missing_skills[:8])}.")
    if experience_score < 100:
        suggestions.append("Experience below the role's requirement — emphasize internships, "
                            "freelance work, or relevant coursework/projects to bridge the gap.")
    if education_score < 100:
        suggestions.append("Education section doesn't clearly match the JD's stated requirement; "
                            "make sure your degree/branch is stated explicitly.")
    if project_score < 60:
        suggestions.append("Add 1-2 projects that use the technologies mentioned in the job description.")
    if certification_score < 40:
        suggestions.append("Relevant certifications could strengthen this application.")
    if not suggestions:
        suggestions.append("Strong match — no major gaps detected.")

    return {
        "skill_score": skill_score,
        "keyword_score": keyword_score,
        "education_score": education_score,
        "experience_score": experience_score,
        "project_score": project_score,
        "certification_score": certification_score,
        "final_score": final_score,
        "matching_skills": matching_skills,
        "missing_skills": missing_skills,
        "suggestions": suggestions,
        "status": _score_to_status(final_score),
    }


def _score_to_status(score: float) -> str:
    if score >= config.SCORE_BAND_SHORTLIST:
        return "shortlisted"
    if score >= config.SCORE_BAND_REVIEW:
        return "review"
    return "rejected"


def semantic_similarity(resume_text: str, jd_text: str) -> float:
    """TF-IDF + cosine similarity between full resume text and JD text,
    used as a supplementary signal alongside the structured ATS score."""
    vectorizer = TfidfVectorizer(max_features=config.TFIDF_MAX_FEATURES, stop_words="english")
    try:
        tfidf = vectorizer.fit_transform([resume_text, jd_text])
    except ValueError:
        return 0.0
    sim = cosine_similarity(tfidf[0:1], tfidf[1:2])[0][0]
    return round(float(sim) * 100, 2)
