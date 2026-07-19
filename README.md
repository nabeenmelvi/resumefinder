# AI Resume Screening & ATS System

An AI-powered Resume Screening and Applicant Tracking System built with
Python and Streamlit. It parses resumes (PDF/DOCX), matches them against
job descriptions, computes a weighted ATS compatibility score, ranks
candidates using semantic similarity, and gives recruiters a dashboard
with analytics, search/filter, and export tools.

## What's included (working, tested)

| Feature | Status |
|---|---|
| Admin/Recruiter login, secure PBKDF2 password hashing, sessions | ✅ Full |
| Resume upload (PDF/DOCX, single & multi-file, drag-and-drop) | ✅ Full |
| Resume parsing (name, email, phone, links, skills, education, experience, projects, certifications, languages, objective) | ✅ Full |
| Job description parsing (skills, keywords, education, experience, soft skills) | ✅ Full |
| ATS matching engine (6-factor weighted score, 0-100, missing/matching skills, suggestions) | ✅ Full |
| Resume ranking (TF-IDF + Sentence-Transformer semantic similarity, blended score) | ✅ Full, with automatic TF-IDF fallback if embedding model can't be downloaded |
| AI recommendation engine (Top-N, strengths/weaknesses, suggested role) | ✅ Full |
| Resume quality checker (length, action verbs, missing sections, repeated words) | ✅ Full (heuristic, dependency-free) |
| Duplicate detection (exact hash + near-duplicate cosine similarity) | ✅ Full |
| Recruiter dashboard (funnel, score distribution, top skills, experience/education charts, skill heatmap) | ✅ Full |
| Search & filter candidates | ✅ Full |
| Candidate profile viewer with ATS match history | ✅ Full |
| Export (CSV, Excel, PDF) | ✅ Full |
| Synthetic data generator (Faker-based resumes + JDs) | ✅ Full — defaults to 50 resumes/10 JDs for a fast demo; pass `--resumes 1000 --jds 100` to match the original spec |
| Unit tests (auth, parser, ATS scoring, duplicate detection) | ✅ 13 tests, all passing |
| KNN / Random Forest / XGBoost recommendation models | ⚙️ Not built — the current recommendation engine uses rule-based scoring + semantic similarity instead, which is more explainable for an ATS use case. Can be added as an alternative ranking mode. |
| Full diagram set (ERD/DFD/UML in the doc) | ⚙️ Not built — `documentation/` has a written architecture overview instead of drawn diagrams |
| Grammar checking via a real NLP grammar model | ⚙️ Heuristic only (no external grammar API wired in) |

Everything marked ✅ is real, runnable code — no placeholders. Ask and I'll build out any ⚙️ item next.

## Project Structure

```
AI_Resume_ATS/
├── app.py                     # Streamlit entry point (all UI pages)
├── config.py                  # Central configuration
├── database.py                # SQLite schema + data access layer
├── requirements.txt
├── parser/
│   ├── resume_parser.py       # PDF/DOCX -> structured fields
│   └── jd_parser.py           # Job description -> structured requirements
├── ats/
│   ├── matching_engine.py     # Weighted ATS scoring
│   └── duplicate_detector.py  # Exact + near-duplicate detection
├── ml/
│   ├── ranking.py             # TF-IDF / Sentence-Transformer ranking
│   └── recommendation.py      # Top-N recommendation with explanations
├── dashboard/
│   └── analytics.py           # Aggregation + Plotly charts
├── utils/
│   ├── auth.py                # Password hashing, login, sessions
│   ├── exporters.py           # CSV / Excel / PDF export
│   └── helpers.py             # Shared small utilities
├── datasets/
│   └── generate_synthetic_data.py  # Faker-based demo data generator
├── tests/                     # Unit tests (unittest)
├── uploads/                   # Uploaded resume files land here
├── reports/                   # Generated report files
└── documentation/             # Architecture notes
```

## Installation

```bash
cd AI_Resume_ATS
pip install -r requirements.txt --break-system-packages   # or use a venv

# Optional but recommended for best name extraction:
python -m spacy download en_core_web_sm
```

> Note: `sentence-transformers` needs to download model weights the first
> time it runs (~90MB). If there's no internet access at runtime, the
> ranking module automatically falls back to TF-IDF cosine similarity —
> the app keeps working either way.

## How to Run

```bash
streamlit run app.py
```

Then open the URL Streamlit prints (usually `http://localhost:8501`).

**Demo login:** username `admin`, password `Admin@123` (auto-created on
first run). Recruiters can self-register from the Login screen's
"Register" tab.

## Typical Workflow

1. **Upload Resumes** — drag and drop PDF/DOCX files; they're parsed and
   stored automatically, with duplicate detection.
2. **Job Descriptions** — paste a JD; it's parsed into required skills,
   experience, education, and keywords.
3. **ATS Matching** — pick a JD and run matching against all uploaded
   resumes to get a 0-100 score per candidate.
4. **Ranking & Recommendations** — see candidates re-ranked with semantic
   similarity blended in, plus a Top-10 list with strengths/weaknesses.
5. **Search Candidates** — filter by skill/experience, view full profiles.
6. **Dashboard** — funnel metrics, charts, and exportable reports.

## Generating Demo Data

```bash
python -m datasets.generate_synthetic_data --resumes 50 --jds 10
```

This writes `.docx` resumes to `datasets/synthetic_resumes/` and `.txt`
job descriptions to `datasets/synthetic_jds/`, which you can then upload
through the app's "Upload Resumes" and "Job Descriptions" pages.

## Running Tests

```bash
python -m unittest discover -s tests -v
```

## ATS Scoring Formula

```
final_score = 0.35 * skill_match
             + 0.15 * keyword_match
             + 0.15 * education_match
             + 0.20 * experience_match
             + 0.10 * project_match
             + 0.05 * certification_match
```

Weights are configurable in `config.py`. Score bands: ≥70 shortlisted,
50-70 review, <50 rejected (also configurable).

## Future Improvements

- Add XGBoost/Random-Forest based ranking as a selectable alternative
  to the current rule-based + semantic-similarity approach
- Wire in a real grammar-checking API (e.g. LanguageTool) for the
  resume quality checker
- Add ERD/DFD/UML diagrams and a fuller literature survey to `documentation/`
- Bulk export of all candidate profiles as individual PDF report cards
- Role-based permissions split between Admin and Recruiter (currently
  both roles have the same access)

## License

Provided as-is for educational / portfolio use.
