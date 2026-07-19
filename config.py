"""
config.py
Central configuration for the AI Resume Screening & ATS System.
All paths, constants, and tunable parameters live here so the rest of
the codebase never hardcodes a magic string.
"""

import os
from pathlib import Path

# ----------------------------------------------------------------------
# Base paths
# ----------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent

DATABASE_PATH = BASE_DIR / "database.db"
UPLOADS_DIR = BASE_DIR / "uploads"
REPORTS_DIR = BASE_DIR / "reports"
DATASETS_DIR = BASE_DIR / "datasets"
LOGS_DIR = BASE_DIR / "logs"

for _dir in (UPLOADS_DIR, REPORTS_DIR, DATASETS_DIR, LOGS_DIR):
    _dir.mkdir(parents=True, exist_ok=True)

# ----------------------------------------------------------------------
# Auth
# ----------------------------------------------------------------------
SESSION_TIMEOUT_MINUTES = 60
MIN_PASSWORD_LENGTH = 8

# ----------------------------------------------------------------------
# Resume parsing
# ----------------------------------------------------------------------
ALLOWED_RESUME_EXTENSIONS = {".pdf", ".docx"}
MAX_UPLOAD_SIZE_MB = 10

# ----------------------------------------------------------------------
# ATS scoring weights (must sum to 1.0)
# ----------------------------------------------------------------------
ATS_WEIGHTS = {
    "skill_match": 0.35,
    "keyword_match": 0.15,
    "education_match": 0.15,
    "experience_match": 0.20,
    "project_match": 0.10,
    "certification_match": 0.05,
}

# Score bands used for shortlist / reject decisions in the dashboard
SCORE_BAND_SHORTLIST = 70
SCORE_BAND_REVIEW = 50

# ----------------------------------------------------------------------
# ML / NLP
# ----------------------------------------------------------------------
SENTENCE_TRANSFORMER_MODEL = "all-MiniLM-L6-v2"
TFIDF_MAX_FEATURES = 5000
DUPLICATE_SIMILARITY_THRESHOLD = 0.92  # cosine similarity above this = duplicate

# ----------------------------------------------------------------------
# Logging
# ----------------------------------------------------------------------
LOG_FILE = LOGS_DIR / "app.log"
LOG_LEVEL = "INFO"
