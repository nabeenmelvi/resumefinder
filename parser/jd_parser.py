"""
parser/jd_parser.py
Extracts structured requirements from a raw Job Description text.
Reuses the skill vocabulary and heuristics from resume_parser to stay
consistent with what the ATS matching engine expects.
"""

import re
from parser.resume_parser import SKILL_VOCABULARY

SOFT_SKILL_VOCAB = [
    "communication", "leadership", "teamwork", "problem solving",
    "adaptability", "creativity", "time management", "collaboration",
    "critical thinking", "attention to detail", "work ethic",
]

EDUCATION_KEYWORDS = [
    "b.tech", "btech", "b.e", "be", "m.tech", "mtech", "bachelor", "master",
    "phd", "mba", "bca", "mca", "b.sc", "m.sc", "diploma",
]


def extract_required_skills(text: str) -> list:
    lower = text.lower()
    found = set()
    for skill in SKILL_VOCABULARY:
        pattern = r"(?<![a-zA-Z0-9])" + re.escape(skill) + r"(?![a-zA-Z0-9])"
        if re.search(pattern, lower):
            found.add(skill)
    return sorted(found)


def extract_soft_skills(text: str) -> list:
    lower = text.lower()
    return sorted({s for s in SOFT_SKILL_VOCAB if s in lower})


def extract_required_experience(text: str) -> float:
    match = re.search(r"(\d+(\.\d+)?)\s*\+?\s*years?", text, re.IGNORECASE)
    return float(match.group(1)) if match else 0.0


def extract_required_education(text: str) -> str:
    lower = text.lower()
    hits = [kw for kw in EDUCATION_KEYWORDS if kw in lower]
    return ", ".join(sorted(set(hits))) if hits else ""


def extract_keywords(text: str, top_n: int = 25) -> list:
    """Simple frequency-based keyword extraction excluding stopwords."""
    stopwords = {
        "the", "and", "for", "with", "you", "our", "are", "will", "have",
        "this", "that", "from", "your", "job", "role", "team", "work",
        "experience", "skills", "ability", "strong", "years", "using",
    }
    words = re.findall(r"[a-zA-Z][a-zA-Z\-]{2,}", text.lower())
    freq = {}
    for w in words:
        if w in stopwords:
            continue
        freq[w] = freq.get(w, 0) + 1
    ranked = sorted(freq.items(), key=lambda x: -x[1])
    return [w for w, _ in ranked[:top_n]]


def parse_job_description(title: str, text: str) -> dict:
    return {
        "title": title,
        "raw_text": text,
        "required_skills": extract_required_skills(text),
        "required_experience": extract_required_experience(text),
        "required_education": extract_required_education(text),
        "keywords": extract_keywords(text),
        "soft_skills": extract_soft_skills(text),
    }
