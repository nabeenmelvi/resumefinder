"""
dashboard/analytics.py
Aggregation queries and Plotly chart builders for the recruiter
dashboard: applicant funnel, score distribution, top skills, education
and experience breakdowns, word clouds.
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from collections import Counter

from utils.helpers import from_json


def load_ats_results_df(rows) -> pd.DataFrame:
    """rows: list of sqlite3.Row from a JOIN of ats_results + resumes + candidates."""
    records = []
    for r in rows:
        records.append(
            {
                "resume_id": r["resume_id"],
                "name": r["name"],
                "email": r["email"],
                "final_score": r["final_score"],
                "status": r["status"],
                "skills": from_json(r["skills"]),
                "experience_years": r["experience_years"],
                "education": from_json(r["education"]),
            }
        )
    return pd.DataFrame(records)


def funnel_counts(df: pd.DataFrame) -> dict:
    total = len(df)
    shortlisted = int((df["status"] == "shortlisted").sum()) if total else 0
    rejected = int((df["status"] == "rejected").sum()) if total else 0
    review = int((df["status"] == "review").sum()) if total else 0
    avg_score = round(df["final_score"].mean(), 2) if total else 0.0
    return {
        "total": total,
        "shortlisted": shortlisted,
        "rejected": rejected,
        "review": review,
        "avg_score": avg_score,
    }


def score_distribution_chart(df: pd.DataFrame):
    if df.empty:
        return go.Figure()
    fig = px.histogram(df, x="final_score", nbins=20, title="ATS Score Distribution",
                        color_discrete_sequence=["#3498db"])
    fig.update_layout(xaxis_title="ATS Score", yaxis_title="Number of Candidates")
    return fig


def status_pie_chart(df: pd.DataFrame):
    if df.empty:
        return go.Figure()
    counts = df["status"].value_counts().reset_index()
    counts.columns = ["status", "count"]
    fig = px.pie(counts, names="status", values="count", title="Applicant Status Breakdown",
                 color="status",
                 color_discrete_map={"shortlisted": "#2ecc71", "review": "#f39c12", "rejected": "#e74c3c",
                                      "pending": "#95a5a6"})
    return fig


def top_skills_chart(df: pd.DataFrame, top_n: int = 15):
    if df.empty:
        return go.Figure()
    all_skills = Counter()
    for skills in df["skills"]:
        all_skills.update(skills)
    top = all_skills.most_common(top_n)
    if not top:
        return go.Figure()
    skills_df = pd.DataFrame(top, columns=["skill", "count"])
    fig = px.bar(skills_df, x="count", y="skill", orientation="h", title="Top Skills Among Applicants",
                 color_discrete_sequence=["#9b59b6"])
    fig.update_layout(yaxis={"categoryorder": "total ascending"})
    return fig


def experience_distribution_chart(df: pd.DataFrame):
    if df.empty:
        return go.Figure()
    bins = [0, 1, 2, 4, 6, 10, 100]
    labels = ["0-1", "1-2", "2-4", "4-6", "6-10", "10+"]
    df = df.copy()
    df["exp_band"] = pd.cut(df["experience_years"], bins=bins, labels=labels, right=False)
    counts = df["exp_band"].value_counts().reindex(labels).fillna(0).reset_index()
    counts.columns = ["experience_band", "count"]
    fig = px.bar(counts, x="experience_band", y="count", title="Experience Distribution (years)",
                 color_discrete_sequence=["#1abc9c"])
    return fig


def education_distribution_chart(df: pd.DataFrame):
    if df.empty:
        return go.Figure()
    all_edu = Counter()
    for edu_list in df["education"]:
        for e in edu_list:
            all_edu[e[:40]] += 1
    top = all_edu.most_common(10)
    if not top:
        return go.Figure()
    edu_df = pd.DataFrame(top, columns=["education", "count"])
    fig = px.bar(edu_df, x="count", y="education", orientation="h", title="Education Background",
                 color_discrete_sequence=["#e67e22"])
    fig.update_layout(yaxis={"categoryorder": "total ascending"})
    return fig


def skill_heatmap(df: pd.DataFrame, jd_skills: list):
    """Candidate x required-skill matrix heatmap (1 = has skill)."""
    if df.empty or not jd_skills:
        return go.Figure()
    matrix = []
    names = df["name"].tolist()[:30]  # cap for readability
    for skills in df["skills"].tolist()[:30]:
        skill_set = {s.lower() for s in skills}
        matrix.append([1 if s in skill_set else 0 for s in jd_skills])
    fig = go.Figure(data=go.Heatmap(z=matrix, x=jd_skills, y=names, colorscale="Greens"))
    fig.update_layout(title="Candidate Skill Coverage Heatmap")
    return fig
