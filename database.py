"""
database.py
SQLite data-access layer for the AI Resume Screening & ATS System.

Design notes
------------
- A single module owns the schema and all read/write helpers so that no
  other module writes raw SQL. This keeps the data layer testable and
  swappable (e.g. to Postgres) later.
- Connections are opened per-call via a context manager to keep this
  safe for Streamlit's rerun model (no shared long-lived connection).
"""

import sqlite3
import logging
from contextlib import contextmanager
from datetime import datetime

import config

logging.basicConfig(
    filename=str(config.LOG_FILE),
    level=config.LOG_LEVEL,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    user_id         INTEGER PRIMARY KEY AUTOINCREMENT,
    username        TEXT UNIQUE NOT NULL,
    password_hash   TEXT NOT NULL,
    salt            TEXT NOT NULL,
    role            TEXT NOT NULL CHECK(role IN ('admin', 'recruiter')),
    full_name       TEXT,
    email           TEXT,
    created_at      TEXT NOT NULL,
    last_login      TEXT
);

CREATE TABLE IF NOT EXISTS candidates (
    candidate_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    name            TEXT,
    email           TEXT,
    phone           TEXT,
    address         TEXT,
    linkedin        TEXT,
    github          TEXT,
    college         TEXT,
    created_at      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS resumes (
    resume_id           INTEGER PRIMARY KEY AUTOINCREMENT,
    candidate_id         INTEGER REFERENCES candidates(candidate_id),
    file_name            TEXT NOT NULL,
    file_path            TEXT NOT NULL,
    file_hash            TEXT NOT NULL,
    raw_text             TEXT,
    skills               TEXT,       -- JSON list
    experience_years     REAL,
    education             TEXT,       -- JSON list
    certifications        TEXT,       -- JSON list
    projects              TEXT,       -- JSON list
    languages             TEXT,       -- JSON list
    career_objective       TEXT,
    is_duplicate           INTEGER DEFAULT 0,
    duplicate_of           INTEGER,
    uploaded_by            INTEGER REFERENCES users(user_id),
    uploaded_at             TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS job_descriptions (
    jd_id           INTEGER PRIMARY KEY AUTOINCREMENT,
    title           TEXT NOT NULL,
    raw_text        TEXT NOT NULL,
    required_skills TEXT,   -- JSON list
    required_experience REAL,
    required_education  TEXT,
    keywords         TEXT,  -- JSON list
    soft_skills      TEXT,  -- JSON list
    created_by       INTEGER REFERENCES users(user_id),
    created_at       TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS ats_results (
    result_id           INTEGER PRIMARY KEY AUTOINCREMENT,
    resume_id           INTEGER REFERENCES resumes(resume_id),
    jd_id                INTEGER REFERENCES job_descriptions(jd_id),
    skill_score          REAL,
    keyword_score        REAL,
    education_score       REAL,
    experience_score      REAL,
    project_score         REAL,
    certification_score   REAL,
    final_score            REAL,
    matching_skills         TEXT,  -- JSON list
    missing_skills           TEXT,  -- JSON list
    suggestions               TEXT,  -- JSON list
    status                     TEXT DEFAULT 'pending' CHECK(status IN ('pending','shortlisted','rejected','review')),
    created_at                 TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS recommendations (
    rec_id              INTEGER PRIMARY KEY AUTOINCREMENT,
    resume_id           INTEGER REFERENCES resumes(resume_id),
    jd_id                INTEGER REFERENCES job_descriptions(jd_id),
    rank                  INTEGER,
    reason                 TEXT,
    strengths                TEXT,  -- JSON list
    weaknesses                TEXT,  -- JSON list
    suitable_role              TEXT,
    created_at                  TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS reports (
    report_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    jd_id           INTEGER REFERENCES job_descriptions(jd_id),
    report_type     TEXT,
    file_path       TEXT,
    generated_by    INTEGER REFERENCES users(user_id),
    generated_at    TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS logs (
    log_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id     INTEGER,
    action      TEXT,
    detail      TEXT,
    created_at  TEXT NOT NULL
);
"""


@contextmanager
def get_connection():
    conn = sqlite3.connect(str(config.DATABASE_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        logger.exception("Database error, rolled back transaction")
        raise
    finally:
        conn.close()


def init_db():
    """Create all tables if they do not already exist."""
    with get_connection() as conn:
        conn.executescript(SCHEMA)
    logger.info("Database initialized at %s", config.DATABASE_PATH)


def log_action(user_id, action, detail=""):
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO logs (user_id, action, detail, created_at) VALUES (?, ?, ?, ?)",
            (user_id, action, detail, datetime.utcnow().isoformat()),
        )


# ----------------------------------------------------------------------
# Generic helpers used by higher-level modules
# ----------------------------------------------------------------------
def execute(query, params=(), fetch=None):
    """
    Generic execute helper.
    fetch=None  -> no return (INSERT/UPDATE/DELETE), returns lastrowid
    fetch='one' -> returns a single Row or None
    fetch='all' -> returns list of Rows
    """
    with get_connection() as conn:
        cur = conn.execute(query, params)
        if fetch == "one":
            return cur.fetchone()
        if fetch == "all":
            return cur.fetchall()
        return cur.lastrowid


if __name__ == "__main__":
    init_db()
    print(f"Database ready at {config.DATABASE_PATH}")
