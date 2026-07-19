"""
parser/resume_parser.py
Extracts structured candidate data from PDF / DOCX resumes.

Pipeline:
  1. Extract raw text (PyMuPDF for PDF, python-docx for DOCX)
  2. Run regex-based extraction for contact info (email, phone, links)
  3. Run section-based extraction for skills / education / experience /
     projects / certifications / languages / objective
  4. Use spaCy NER as a fallback / cross-check for the candidate's name
"""

import re
import hashlib
import logging
from pathlib import Path

import fitz  # PyMuPDF
import docx  # python-docx

logger = logging.getLogger(__name__)

# ----------------------------------------------------------------------
# spaCy is optional at import time: if the model isn't downloaded the
# parser still works using regex/heuristics, just without NER name
# extraction as a fallback.
# ----------------------------------------------------------------------
_NLP = None


def _get_nlp():
    global _NLP
    if _NLP is None:
        try:
            import spacy

            try:
                _NLP = spacy.load("en_core_web_sm")
            except OSError:
                logger.warning("spaCy model 'en_core_web_sm' not found; run "
                                "`python -m spacy download en_core_web_sm`. "
                                "Falling back to blank English pipeline.")
                _NLP = spacy.blank("en")
        except ImportError:
            logger.warning("spaCy not installed; name NER fallback disabled.")
            _NLP = False
    return _NLP


# ----------------------------------------------------------------------
# Regex patterns
# ----------------------------------------------------------------------
EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}")
PHONE_RE = re.compile(r"(?:(?:\+?\d{1,3}[\s\-]?)?(?:\(?\d{3,4}\)?[\s\-]?)?\d{3,4}[\s\-]?\d{3,4})")
LINKEDIN_RE = re.compile(r"(https?://)?(www\.)?linkedin\.com/[a-zA-Z0-9\-_/]+", re.IGNORECASE)
GITHUB_RE = re.compile(r"(https?://)?(www\.)?github\.com/[a-zA-Z0-9\-_/]+", re.IGNORECASE)

SECTION_HEADERS = {
    "skills": [r"technical skills", r"skills", r"core competencies"],
    "experience": [r"work experience", r"experience", r"employment history", r"internship"],
    "education": [r"education", r"academic background", r"qualifications"],
    "certifications": [r"certifications?", r"licenses?"],
    "projects": [r"projects?", r"academic projects?"],
    "languages": [r"languages?( known)?"],
    "objective": [r"career objective", r"objective", r"professional summary", r"summary"],
}

# A reasonably broad seed skill vocabulary used for matching against
# free text when no explicit "Skills" section is well-formed. This can
# be extended/replaced with a larger taxonomy file in production.
SKILL_VOCABULARY = [
    "python", "java", "c++", "c#", "javascript", "typescript", "sql", "r",
    "html", "css", "react", "angular", "vue", "node.js", "django", "flask",
    "streamlit", "fastapi", "spring boot", "machine learning", "deep learning",
    "nlp", "computer vision", "data analysis", "data science", "pandas",
    "numpy", "scikit-learn", "tensorflow", "pytorch", "keras", "opencv",
    "sql server", "mysql", "postgresql", "mongodb", "sqlite", "aws", "azure",
    "gcp", "docker", "kubernetes", "git", "github", "linux", "excel",
    "power bi", "tableau", "spark", "hadoop", "rest api", "graphql",
    "microservices", "agile", "scrum", "ci/cd", "jenkins", "figma",
    "communication", "leadership", "problem solving", "teamwork",
]

ACTION_VERBS = [
    "developed", "designed", "implemented", "built", "led", "managed",
    "created", "improved", "optimized", "automated", "analyzed", "deployed",
    "collaborated", "achieved", "reduced", "increased", "launched",
]


def compute_file_hash(file_bytes: bytes) -> str:
    return hashlib.sha256(file_bytes).hexdigest()


# ----------------------------------------------------------------------
# Text extraction
# ----------------------------------------------------------------------
def extract_text_from_pdf(file_path: str) -> str:
    text_parts = []
    with fitz.open(file_path) as doc:
        for page in doc:
            text_parts.append(page.get_text())
    return "\n".join(text_parts)


def extract_text_from_docx(file_path: str) -> str:
    document = docx.Document(file_path)
    return "\n".join(p.text for p in document.paragraphs)


def extract_text(file_path: str) -> str:
    ext = Path(file_path).suffix.lower()
    if ext == ".pdf":
        return extract_text_from_pdf(file_path)
    if ext == ".docx":
        return extract_text_from_docx(file_path)
    raise ValueError(f"Unsupported file type: {ext}")


# ----------------------------------------------------------------------
# Section splitting
# ----------------------------------------------------------------------
def _split_sections(text: str) -> dict:
    """
    Splits resume text into sections keyed by our canonical section
    names, using the SECTION_HEADERS patterns as line-level anchors.
    """
    lines = text.split("\n")
    header_positions = []  # (line_idx, section_key)

    for idx, line in enumerate(lines):
        clean = line.strip().lower().strip(":")
        if not clean or len(clean) > 40:
            continue
        for section_key, patterns in SECTION_HEADERS.items():
            for pat in patterns:
                if re.fullmatch(pat, clean):
                    header_positions.append((idx, section_key))
                    break

    header_positions.sort(key=lambda x: x[0])
    sections = {}
    for i, (idx, key) in enumerate(header_positions):
        end = header_positions[i + 1][0] if i + 1 < len(header_positions) else len(lines)
        sections[key] = "\n".join(lines[idx + 1:end]).strip()
    return sections


# ----------------------------------------------------------------------
# Field extractors
# ----------------------------------------------------------------------
def extract_contact_info(text: str) -> dict:
    email_match = EMAIL_RE.search(text)
    linkedin_match = LINKEDIN_RE.search(text)
    github_match = GITHUB_RE.search(text)

    # Phone: search line by line to reduce false positives from dates/years
    phone = None
    for line in text.split("\n")[:40]:
        m = PHONE_RE.search(line)
        if m and len(re.sub(r"\D", "", m.group())) >= 10:
            phone = m.group().strip()
            break

    return {
        "email": email_match.group() if email_match else None,
        "phone": phone,
        "linkedin": linkedin_match.group() if linkedin_match else None,
        "github": github_match.group() if github_match else None,
    }


def extract_name(text: str) -> str:
    """Heuristic: try spaCy NER on the top of the resume, fall back to the
    first non-empty line that looks like a name (no digits, no @, <=4 words)."""
    header_chunk = "\n".join(text.split("\n")[:6])

    nlp = _get_nlp()
    if nlp and nlp is not False:
        try:
            doc = nlp(header_chunk)
            persons = [ent.text.strip() for ent in doc.ents if ent.label_ == "PERSON"]
            if persons:
                return persons[0]
        except Exception:
            logger.exception("spaCy NER failed, falling back to heuristic name extraction")

    for line in text.split("\n"):
        clean = line.strip()
        if not clean:
            continue
        if "@" in clean or any(ch.isdigit() for ch in clean):
            continue
        words = clean.split()
        if 1 <= len(words) <= 4 and all(w[0].isupper() for w in words if w[0].isalpha()):
            return clean
    return "Unknown Candidate"


def extract_skills(text: str, sections: dict) -> list:
    haystack = sections.get("skills", "") or text
    haystack_lower = haystack.lower()
    found = set()

    for skill in SKILL_VOCABULARY:
        pattern = r"(?<![a-zA-Z0-9])" + re.escape(skill) + r"(?![a-zA-Z0-9])"
        if re.search(pattern, haystack_lower):
            found.add(skill)

    # also split on commas/bullets to pick up skills not in the vocabulary
    tokens = re.split(r"[,\n•|/]", sections.get("skills", ""))
    extra = {t.strip().lower() for t in tokens if 1 < len(t.strip()) <= 30}
    return sorted(found | {e for e in extra if e})


def extract_experience_years(text: str, sections: dict) -> float:
    """Estimate total years of experience from date ranges like
    '2019 - 2022' or 'Jan 2020 - Present' found in the experience section."""
    haystack = sections.get("experience", "") or text
    year_ranges = re.findall(r"(20\d{2}|19\d{2})\s*[-–to]+\s*(20\d{2}|present|current)", haystack, re.IGNORECASE)

    total_months = 0
    from datetime import datetime
    current_year = datetime.utcnow().year

    for start, end in year_ranges:
        start_year = int(start)
        end_year = current_year if end.lower() in ("present", "current") else int(end)
        if end_year >= start_year:
            total_months += (end_year - start_year) * 12

    if total_months:
        return round(total_months / 12, 1)

    # Fallback: look for an explicit "X years" mention
    match = re.search(r"(\d+(\.\d+)?)\s*\+?\s*years?", text, re.IGNORECASE)
    return float(match.group(1)) if match else 0.0


def extract_list_section(sections: dict, key: str) -> list:
    raw = sections.get(key, "")
    if not raw:
        return []
    parts = re.split(r"[\n•\-–|]", raw)
    return [p.strip() for p in parts if p.strip() and len(p.strip()) > 1]


def check_grammar_flags(text: str) -> list:
    """Lightweight, dependency-free heuristic checks (no external grammar
    API). Flags common resume-quality issues."""
    issues = []
    word_count = len(text.split())

    if word_count < 150:
        issues.append("Resume seems too short (<150 words); add more detail on experience/projects.")
    if word_count > 1200:
        issues.append("Resume seems too long (>1200 words); consider trimming to 1-2 pages.")

    lower = text.lower()
    verb_hits = sum(1 for v in ACTION_VERBS if v in lower)
    if verb_hits < 3:
        issues.append("Few action verbs detected (e.g. 'developed', 'led'); "
                       "use strong action verbs to describe achievements.")

    if not EMAIL_RE.search(text):
        issues.append("No email address detected.")
    if "objective" not in lower and "summary" not in lower:
        issues.append("No professional summary / career objective section detected.")

    # crude repeated-word check (naive grammar signal)
    words = re.findall(r"\b\w+\b", lower)
    for i in range(len(words) - 1):
        if words[i] == words[i + 1] and len(words[i]) > 2:
            issues.append(f"Possible repeated word: '{words[i]} {words[i+1]}'.")
            break

    return issues


# ----------------------------------------------------------------------
# Public entry point
# ----------------------------------------------------------------------
def parse_resume(file_path: str) -> dict:
    """
    Parses a single resume file and returns a dict of structured fields
    ready to be persisted via database.py.
    """
    text = extract_text(file_path)
    if not text.strip():
        raise ValueError("No extractable text found in resume (possibly a scanned image PDF).")

    sections = _split_sections(text)
    contact = extract_contact_info(text)

    result = {
        "raw_text": text,
        "name": extract_name(text),
        "email": contact["email"],
        "phone": contact["phone"],
        "linkedin": contact["linkedin"],
        "github": contact["github"],
        "skills": extract_skills(text, sections),
        "experience_years": extract_experience_years(text, sections),
        "education": extract_list_section(sections, "education"),
        "certifications": extract_list_section(sections, "certifications"),
        "projects": extract_list_section(sections, "projects"),
        "languages": extract_list_section(sections, "languages"),
        "career_objective": sections.get("objective", "").strip()[:1000],
        "quality_flags": check_grammar_flags(text),
    }
    return result


if __name__ == "__main__":
    import sys

    if len(sys.argv) != 2:
        print("Usage: python resume_parser.py <path_to_resume>")
        sys.exit(1)

    parsed = parse_resume(sys.argv[1])
    import json

    print(json.dumps(parsed, indent=2, default=str))
