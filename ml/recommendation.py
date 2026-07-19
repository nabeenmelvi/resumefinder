"""
ml/recommendation.py
Builds the "Top N candidates" recommendation with a plain-English
explanation of why each candidate was selected, their strengths,
weaknesses, and a suggested job role based on their dominant skills.
"""

ROLE_SKILL_MAP = {
    "Data Scientist": {"python", "pandas", "numpy", "scikit-learn", "machine learning", "data science"},
    "ML Engineer": {"tensorflow", "pytorch", "keras", "deep learning", "machine learning", "python"},
    "Backend Developer": {"django", "flask", "node.js", "spring boot", "sql", "rest api", "microservices"},
    "Frontend Developer": {"react", "angular", "vue", "html", "css", "javascript", "typescript"},
    "Full Stack Developer": {"react", "node.js", "django", "flask", "javascript", "sql", "html", "css"},
    "DevOps Engineer": {"docker", "kubernetes", "aws", "azure", "gcp", "ci/cd", "jenkins", "linux"},
    "Data Analyst": {"excel", "power bi", "tableau", "sql", "data analysis"},
    "NLP Engineer": {"nlp", "python", "machine learning", "deep learning"},
}


def suggest_role(skills: list) -> str:
    skill_set = {s.lower() for s in skills}
    best_role, best_overlap = "General Software Engineer", 0
    for role, role_skills in ROLE_SKILL_MAP.items():
        overlap = len(skill_set & role_skills)
        if overlap > best_overlap:
            best_role, best_overlap = role, overlap
    return best_role


def build_recommendation(candidate: dict, jd: dict, top_n_missing: int = 5) -> dict:
    """
    candidate: a ranked candidate dict (from ml.ranking.rank_candidates),
               expected to also carry 'skills', 'matching_skills',
               'missing_skills', 'experience_years', 'name'.
    """
    matching = candidate.get("matching_skills", [])
    missing = candidate.get("missing_skills", [])[:top_n_missing]
    blended = candidate.get("blended_score", candidate.get("final_score", 0))

    strengths = []
    if matching:
        strengths.append(f"Strong overlap on {len(matching)} required skill(s): {', '.join(matching[:6])}.")
    if candidate.get("experience_score", 0) >= 100:
        strengths.append("Meets or exceeds the experience requirement.")
    if candidate.get("project_score", 0) >= 70:
        strengths.append("Relevant, well-documented projects.")
    if not strengths:
        strengths.append("Profile partially aligns with the role.")

    weaknesses = []
    if missing:
        weaknesses.append(f"Missing skills: {', '.join(missing)}.")
    if candidate.get("experience_score", 100) < 100:
        weaknesses.append("Experience is below the stated requirement.")
    if candidate.get("education_score", 100) < 60:
        weaknesses.append("Education background doesn't clearly match the requirement.")
    if not weaknesses:
        weaknesses.append("No major gaps identified.")

    reason = (
        f"Ranked with a blended score of {blended}/100, combining structured ATS "
        f"matching ({candidate.get('final_score', 0)}/100) with semantic similarity "
        f"to the job description ({candidate.get('semantic_score', 0)}/100)."
    )

    return {
        "resume_id": candidate.get("resume_id"),
        "name": candidate.get("name", "Unknown"),
        "rank": candidate.get("rank"),
        "blended_score": blended,
        "reason": reason,
        "strengths": strengths,
        "weaknesses": weaknesses,
        "suitable_role": suggest_role(candidate.get("skills", [])),
    }


def top_n_recommendations(ranked_candidates: list, jd: dict, n: int = 10) -> list:
    return [build_recommendation(c, jd) for c in ranked_candidates[:n]]
