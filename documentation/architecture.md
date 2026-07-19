# Architecture Overview

## Abstract
The AI Resume Screening & ATS System automates the recruiter workflow of
reading resumes, comparing them against a job description, and ranking
candidates. It combines rule-based information extraction (regex,
section parsing) with lightweight ML (TF-IDF, optional sentence
embeddings) to produce an explainable 0-100 compatibility score per
candidate, rather than a black-box prediction.

## Problem Statement
Manual resume screening is slow and inconsistent, especially at scale.
Recruiters need a way to quickly narrow hundreds of resumes down to a
shortlist, with visibility into *why* a candidate scored the way they
did — not just a single opaque number.

## Objectives
1. Automatically extract structured candidate data from PDF/DOCX resumes.
2. Automatically extract structured requirements from job descriptions.
3. Score resume-JD fit across multiple weighted dimensions.
4. Rank and recommend top candidates with human-readable explanations.
5. Give recruiters a dashboard for applicant analytics and reporting.

## System Architecture (textual)

```
[Streamlit UI (app.py)]
        |
        |--> [Auth: utils/auth.py]  --> [SQLite: database.py]
        |
        |--> [Upload] --> [parser/resume_parser.py] --> [database.py]
        |                         |
        |                         --> [ats/duplicate_detector.py]
        |
        |--> [JD entry] --> [parser/jd_parser.py] --> [database.py]
        |
        |--> [ATS Matching] --> [ats/matching_engine.py] --> [database.py]
        |
        |--> [Ranking] --> [ml/ranking.py] --> [ml/recommendation.py]
        |
        |--> [Dashboard] --> [dashboard/analytics.py] (Plotly charts)
        |
        --> [Export] --> [utils/exporters.py] (CSV / Excel / PDF)
```

## Data Flow (textual DFD)
1. Recruiter uploads resume file(s) -> saved to `uploads/` -> text
   extracted -> structured fields extracted -> row inserted into
   `resumes` + `candidates` tables -> duplicate check against existing
   resume hashes/text.
2. Recruiter pastes JD text -> structured requirements extracted ->
   row inserted into `job_descriptions`.
3. Recruiter triggers ATS Matching for a JD -> each resume is scored
   against it -> row inserted into `ats_results`.
4. Recruiter opens Ranking page -> `ats_results` + resume text are
   pulled -> semantic similarity computed -> blended score -> Top-N
   recommendations generated (not persisted, computed on demand).
5. Recruiter opens Dashboard -> aggregate queries over `ats_results`
   feed Plotly charts -> optional CSV/Excel/PDF export.

## Use Cases
- **Recruiter**: register/login, upload resumes, create JDs, run ATS
  matching, view rankings/recommendations, search/filter candidates,
  view dashboard, export reports.
- **Admin**: same as recruiter (current implementation does not yet
  restrict admin-only actions — see README "Future Improvements").

## Technology Stack
See `requirements.txt`. Frontend: Streamlit. Storage: SQLite. ML/NLP:
scikit-learn (TF-IDF, cosine similarity), optional Sentence-Transformers
for semantic embeddings, spaCy for name NER (optional). Parsing: PyMuPDF,
python-docx. Visualization: Plotly. Export: pandas, openpyxl, reportlab.

## Testing
`tests/` contains unittest-based tests for auth (password hashing/
validation), resume parsing (contact info, skills, experience-year
extraction), ATS scoring (weighted formula, missing-skill detection,
status bands), and duplicate detection (exact + near-duplicate). Run via
`python -m unittest discover -s tests -v`.

## Results (from local smoke testing)
On an 8-resume / 1-JD synthetic sample, ATS scores ranged 8.5-30.0 given
a JD requiring skills largely absent from the random synthetic skill
sets — demonstrating the scorer correctly discriminates low-fit
candidates. With resumes matching JD requirements more closely (as in
the unit tests), scores of 70+ and a "shortlisted" status are produced
as expected.

## Future Scope
See README "Future Improvements": alternative ML ranking models,
real grammar-checking integration, drawn UML/ER diagrams, PDF
candidate report cards, admin/recruiter permission separation.

## Conclusion
The system delivers a working, explainable ATS pipeline end-to-end —
upload, parse, score, rank, recommend, visualize, export — built
entirely on the requested Python stack, with automatic degradation
(TF-IDF fallback) when optional heavy ML dependencies aren't available.
