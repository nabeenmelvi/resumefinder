"""
app.py
Main Streamlit entry point for the AI Resume Screening & ATS System.

Run with:
    streamlit run app.py
"""

import json
from datetime import datetime
from pathlib import Path

import streamlit as st
import pandas as pd

import config
import database as db
from utils import auth, helpers, exporters
from parser.resume_parser import parse_resume, compute_file_hash
from parser.jd_parser import parse_job_description
from ats.matching_engine import compute_ats_score
from ats.duplicate_detector import find_exact_duplicate, find_near_duplicate
from ml.ranking import rank_candidates
from ml.recommendation import top_n_recommendations
from dashboard import analytics

st.set_page_config(page_title="AI Resume Screening & ATS", page_icon="📄", layout="wide")

# ----------------------------------------------------------------------
# Bootstrap
# ----------------------------------------------------------------------
db.init_db()
auth.ensure_default_admin()

if "user" not in st.session_state:
    st.session_state.user = None
if "login_time" not in st.session_state:
    st.session_state.login_time = None


# ----------------------------------------------------------------------
# Auth screens
# ----------------------------------------------------------------------
def login_screen():
    st.title("📄 AI Resume Screening & ATS System")
    st.caption("Sign in to continue")

    tab_login, tab_register = st.tabs(["Login", "Register (Recruiter)"])

    with tab_login:
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Login", use_container_width=True)
            if submitted:
                user = auth.authenticate(username, password)
                if user:
                    st.session_state.user = user
                    st.session_state.login_time = datetime.utcnow().isoformat()
                    st.rerun()
                else:
                    st.error("Invalid username or password.")
        st.info("Demo admin account: **admin** / **Admin@123**")

    with tab_register:
        with st.form("register_form"):
            r_username = st.text_input("Choose a username")
            r_password = st.text_input("Choose a password", type="password")
            r_name = st.text_input("Full name")
            r_email = st.text_input("Email")
            r_submitted = st.form_submit_button("Create Recruiter Account", use_container_width=True)
            if r_submitted:
                try:
                    auth.create_user(r_username, r_password, "recruiter", r_name, r_email)
                    st.success("Account created. Please log in from the Login tab.")
                except ValueError as e:
                    st.error(str(e))


def logout():
    db.log_action(st.session_state.user["user_id"], "logout")
    st.session_state.user = None
    st.session_state.login_time = None
    st.rerun()


# ----------------------------------------------------------------------
# Data access helpers (thin wrappers over database.py for this UI)
# ----------------------------------------------------------------------
def save_resume(file, parsed: dict, file_hash: str, uploaded_by: int, dest_path: Path):
    candidate_id = db.execute(
        """INSERT INTO candidates (name, email, phone, address, linkedin, github, college, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (parsed["name"], parsed["email"], parsed["phone"], None, parsed["linkedin"],
         parsed["github"], None, datetime.utcnow().isoformat()),
    )
    resume_id = db.execute(
        """INSERT INTO resumes (candidate_id, file_name, file_path, file_hash, raw_text, skills,
                                 experience_years, education, certifications, projects, languages,
                                 career_objective, uploaded_by, uploaded_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            candidate_id, file.name, str(dest_path), file_hash, parsed["raw_text"],
            helpers.to_json(parsed["skills"]), parsed["experience_years"],
            helpers.to_json(parsed["education"]), helpers.to_json(parsed["certifications"]),
            helpers.to_json(parsed["projects"]), helpers.to_json(parsed["languages"]),
            parsed["career_objective"], uploaded_by, datetime.utcnow().isoformat(),
        ),
    )
    return resume_id


def get_all_resumes():
    return db.execute(
        """SELECT r.*, c.name, c.email, c.phone, c.linkedin, c.github
           FROM resumes r JOIN candidates c ON r.candidate_id = c.candidate_id
           ORDER BY r.uploaded_at DESC""",
        fetch="all",
    )


def get_all_jds():
    return db.execute("SELECT * FROM job_descriptions ORDER BY created_at DESC", fetch="all")


def resume_dict_for_matching(row):
    return {
        "raw_text": row["raw_text"] or "",
        "skills": helpers.from_json(row["skills"]),
        "education": helpers.from_json(row["education"]),
        "experience_years": row["experience_years"] or 0.0,
        "projects": helpers.from_json(row["projects"]),
        "certifications": helpers.from_json(row["certifications"]),
    }


# ----------------------------------------------------------------------
# Pages
# ----------------------------------------------------------------------
def page_upload_resumes():
    st.header("📤 Upload Resumes")
    files = st.file_uploader(
        "Drag and drop PDF or DOCX resumes (multiple allowed)",
        type=["pdf", "docx"], accept_multiple_files=True,
    )
    if files and st.button("Process Uploaded Resumes", type="primary"):
        existing_rows = get_all_resumes()
        existing_hashes = {r["resume_id"]: r["file_hash"] for r in existing_rows}
        existing_texts = {r["resume_id"]: r["raw_text"] or "" for r in existing_rows}

        progress = st.progress(0.0, text="Starting...")
        results = []

        for i, file in enumerate(files):
            dest_path = config.UPLOADS_DIR / file.name
            file_bytes = file.getvalue()
            dest_path.write_bytes(file_bytes)
            file_hash = compute_file_hash(file_bytes)

            try:
                parsed = parse_resume(str(dest_path))
            except Exception as e:
                results.append((file.name, "error", str(e)))
                progress.progress((i + 1) / len(files))
                continue

            exact_dup = find_exact_duplicate(file_hash, existing_hashes)
            near_dup_id, near_sim = find_near_duplicate(parsed["raw_text"], existing_texts)

            resume_id = save_resume(file, parsed, file_hash, st.session_state.user["user_id"], dest_path)

            if exact_dup or near_dup_id:
                dup_source = exact_dup or near_dup_id
                db.execute(
                    "UPDATE resumes SET is_duplicate = 1, duplicate_of = ? WHERE resume_id = ?",
                    (dup_source, resume_id),
                )
                results.append((file.name, "duplicate", f"Matches resume_id {dup_source} (sim={near_sim})"))
            else:
                results.append((file.name, "ok", f"Parsed: {parsed['name']}, {len(parsed['skills'])} skills found"))

            existing_hashes[resume_id] = file_hash
            existing_texts[resume_id] = parsed["raw_text"]
            progress.progress((i + 1) / len(files))

        progress.empty()
        st.success(f"Processed {len(files)} file(s).")
        for name, status, detail in results:
            if status == "ok":
                st.write(f"✅ **{name}** — {detail}")
            elif status == "duplicate":
                st.warning(f"🟡 **{name}** — Duplicate detected: {detail}")
            else:
                st.error(f"❌ **{name}** — {detail}")


def page_job_descriptions():
    st.header("🧾 Job Descriptions")

    with st.expander("➕ Add New Job Description", expanded=True):
        title = st.text_input("Job Title")
        jd_text = st.text_area("Paste Job Description text", height=200)
        if st.button("Save Job Description", type="primary"):
            if not title or not jd_text.strip():
                st.error("Please provide both a title and the JD text.")
            else:
                parsed = parse_job_description(title, jd_text)
                db.execute(
                    """INSERT INTO job_descriptions (title, raw_text, required_skills, required_experience,
                                                       required_education, keywords, soft_skills, created_by, created_at)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (
                        parsed["title"], parsed["raw_text"], helpers.to_json(parsed["required_skills"]),
                        parsed["required_experience"], parsed["required_education"],
                        helpers.to_json(parsed["keywords"]), helpers.to_json(parsed["soft_skills"]),
                        st.session_state.user["user_id"], datetime.utcnow().isoformat(),
                    ),
                )
                st.success(f"Job description '{title}' saved.")
                st.rerun()

    jds = get_all_jds()
    if not jds:
        st.info("No job descriptions yet.")
        return

    st.subheader("Existing Job Descriptions")
    for jd in jds:
        with st.expander(f"{jd['title']}  ·  {jd['created_at'][:10]}"):
            st.write(f"**Required experience:** {jd['required_experience']} years")
            st.write(f"**Required education:** {jd['required_education'] or 'Not specified'}")
            st.write(f"**Required skills:** {', '.join(helpers.from_json(jd['required_skills'])) or 'None detected'}")
            st.write(f"**Soft skills:** {', '.join(helpers.from_json(jd['soft_skills'])) or 'None detected'}")
            st.text_area("Full text", jd["raw_text"], height=120, key=f"jd_text_{jd['jd_id']}", disabled=True)


def page_ats_matching():
    st.header("🎯 ATS Matching Engine")

    jds = get_all_jds()
    resumes = get_all_resumes()

    if not jds:
        st.info("Add a job description first (see 'Job Descriptions' page).")
        return
    if not resumes:
        st.info("Upload resumes first (see 'Upload Resumes' page).")
        return

    jd_options = {f"{j['title']} (#{j['jd_id']})": j for j in jds}
    selected_label = st.selectbox("Select a Job Description to match against", list(jd_options.keys()))
    jd = jd_options[selected_label]
    jd_dict = {
        "raw_text": jd["raw_text"],
        "required_skills": helpers.from_json(jd["required_skills"]),
        "required_education": jd["required_education"],
        "required_experience": jd["required_experience"],
        "keywords": helpers.from_json(jd["keywords"]),
    }

    if st.button("Run ATS Matching for All Candidates", type="primary"):
        progress = st.progress(0.0)
        for i, r in enumerate(resumes):
            resume_dict = resume_dict_for_matching(r)
            score = compute_ats_score(resume_dict, jd_dict)
            db.execute(
                """INSERT INTO ats_results (resume_id, jd_id, skill_score, keyword_score, education_score,
                                             experience_score, project_score, certification_score, final_score,
                                             matching_skills, missing_skills, suggestions, status, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    r["resume_id"], jd["jd_id"], score["skill_score"], score["keyword_score"],
                    score["education_score"], score["experience_score"], score["project_score"],
                    score["certification_score"], score["final_score"],
                    helpers.to_json(score["matching_skills"]), helpers.to_json(score["missing_skills"]),
                    helpers.to_json(score["suggestions"]), score["status"], datetime.utcnow().isoformat(),
                ),
            )
            progress.progress((i + 1) / len(resumes))
        progress.empty()
        st.success(f"ATS scoring complete for {len(resumes)} candidates against '{jd['title']}'.")

    st.divider()
    st.subheader("Results")
    results = db.execute(
        """SELECT ar.*, c.name, c.email
           FROM ats_results ar
           JOIN resumes r ON ar.resume_id = r.resume_id
           JOIN candidates c ON r.candidate_id = c.candidate_id
           WHERE ar.jd_id = ?
           ORDER BY ar.final_score DESC""",
        (jd["jd_id"],), fetch="all",
    )
    if not results:
        st.info("No results yet — click 'Run ATS Matching' above.")
        return

    df = pd.DataFrame([{
        "Name": r["name"], "Email": r["email"], "Final Score": r["final_score"],
        "Status": r["status"], "Skill %": r["skill_score"], "Exp %": r["experience_score"],
        "Edu %": r["education_score"],
    } for r in results])
    st.dataframe(df, use_container_width=True, hide_index=True)

    col1, col2, col3 = st.columns(3)
    col1.download_button("⬇️ Download CSV", exporters.to_csv_bytes(df), "ats_results.csv", "text/csv")
    col2.download_button("⬇️ Download Excel", exporters.to_excel_bytes(df),
                          "ats_results.xlsx", "application/vnd.ms-excel")
    col3.download_button("⬇️ Download PDF", exporters.to_pdf_bytes(f"ATS Results — {jd['title']}", df),
                          "ats_results.pdf", "application/pdf")


def page_ranking_recommendations():
    st.header("🏆 Ranking & AI Recommendations")

    jds = get_all_jds()
    if not jds:
        st.info("Add a job description first.")
        return

    jd_options = {f"{j['title']} (#{j['jd_id']})": j for j in jds}
    selected_label = st.selectbox("Select Job Description", list(jd_options.keys()), key="rank_jd")
    jd = jd_options[selected_label]

    results = db.execute(
        """SELECT ar.*, r.raw_text, r.skills, r.experience_years, c.name, c.email
           FROM ats_results ar
           JOIN resumes r ON ar.resume_id = r.resume_id
           JOIN candidates c ON r.candidate_id = c.candidate_id
           WHERE ar.jd_id = ?""",
        (jd["jd_id"],), fetch="all",
    )
    if not results:
        st.info("Run ATS Matching for this job description first.")
        return

    candidates = [{
        "resume_id": r["resume_id"], "name": r["name"], "raw_text": r["raw_text"] or "",
        "final_score": r["final_score"], "skills": helpers.from_json(r["skills"]),
        "matching_skills": helpers.from_json(r["matching_skills"]),
        "missing_skills": helpers.from_json(r["missing_skills"]),
        "experience_score": r["experience_score"], "education_score": r["education_score"],
        "project_score": r["project_score"],
    } for r in results]

    with st.spinner("Ranking candidates with semantic similarity..."):
        ranked = rank_candidates(jd["raw_text"], candidates)

    st.subheader("Ranked Candidates")
    rank_df = pd.DataFrame([{
        "Rank": c["rank"], "Name": c["name"], "ATS Score": c["final_score"],
        "Semantic Score": c["semantic_score"], "Blended Score": c["blended_score"],
    } for c in ranked])
    st.dataframe(rank_df, use_container_width=True, hide_index=True)

    st.subheader("Top 10 AI Recommendations")
    recs = top_n_recommendations(ranked, jd, n=10)
    for rec in recs:
        with st.container(border=True):
            c1, c2 = st.columns([3, 1])
            c1.markdown(f"**#{rec['rank']} — {rec['name']}**  ·  Suitable role: *{rec['suitable_role']}*")
            c2.metric("Blended Score", f"{rec['blended_score']}/100")
            st.caption(rec["reason"])
            colA, colB = st.columns(2)
            with colA:
                st.markdown("**Strengths**")
                for s in rec["strengths"]:
                    st.write(f"✅ {s}")
            with colB:
                st.markdown("**Weaknesses**")
                for w in rec["weaknesses"]:
                    st.write(f"⚠️ {w}")


def page_dashboard():
    st.header("📊 Recruiter Dashboard")

    jds = get_all_jds()
    jd_filter_options = ["All Job Descriptions"] + [f"{j['title']} (#{j['jd_id']})" for j in jds]
    jd_choice = st.selectbox("Filter by Job Description", jd_filter_options)

    if jd_choice == "All Job Descriptions":
        rows = db.execute(
            """SELECT ar.*, r.skills, r.experience_years, r.education, c.name, c.email
               FROM ats_results ar
               JOIN resumes r ON ar.resume_id = r.resume_id
               JOIN candidates c ON r.candidate_id = c.candidate_id""",
            fetch="all",
        )
        jd_skills = []
    else:
        jd_id = int(jd_choice.split("#")[-1].rstrip(")"))
        rows = db.execute(
            """SELECT ar.*, r.skills, r.experience_years, r.education, c.name, c.email
               FROM ats_results ar
               JOIN resumes r ON ar.resume_id = r.resume_id
               JOIN candidates c ON r.candidate_id = c.candidate_id
               WHERE ar.jd_id = ?""",
            (jd_id,), fetch="all",
        )
        jd_row = next(j for j in jds if j["jd_id"] == jd_id)
        jd_skills = helpers.from_json(jd_row["required_skills"])

    df = analytics.load_ats_results_df(rows)
    counts = analytics.funnel_counts(df)

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Total Applicants", counts["total"])
    c2.metric("Shortlisted", counts["shortlisted"])
    c3.metric("Under Review", counts["review"])
    c4.metric("Rejected", counts["rejected"])
    c5.metric("Avg ATS Score", counts["avg_score"])

    if df.empty:
        st.info("Run ATS Matching first to populate the dashboard.")
        return

    col1, col2 = st.columns(2)
    col1.plotly_chart(analytics.status_pie_chart(df), use_container_width=True)
    col2.plotly_chart(analytics.score_distribution_chart(df), use_container_width=True)

    col3, col4 = st.columns(2)
    col3.plotly_chart(analytics.top_skills_chart(df), use_container_width=True)
    col4.plotly_chart(analytics.experience_distribution_chart(df), use_container_width=True)

    st.plotly_chart(analytics.education_distribution_chart(df), use_container_width=True)

    if jd_skills:
        st.plotly_chart(analytics.skill_heatmap(df, jd_skills), use_container_width=True)

    st.subheader("Export Full Report")
    export_df = df.drop(columns=["skills", "education"])
    e1, e2, e3 = st.columns(3)
    e1.download_button("⬇️ CSV", exporters.to_csv_bytes(export_df), "dashboard_report.csv", "text/csv")
    e2.download_button("⬇️ Excel", exporters.to_excel_bytes(export_df), "dashboard_report.xlsx",
                        "application/vnd.ms-excel")
    e3.download_button("⬇️ PDF", exporters.to_pdf_bytes("Recruiter Analytics Report", export_df),
                        "dashboard_report.pdf", "application/pdf")


def page_search_candidates():
    st.header("🔍 Search & Filter Candidates")

    resumes = get_all_resumes()
    if not resumes:
        st.info("No candidates uploaded yet.")
        return

    df = pd.DataFrame([{
        "resume_id": r["resume_id"], "Name": r["name"], "Email": r["email"],
        "Skills": ", ".join(helpers.from_json(r["skills"])),
        "Experience (yrs)": r["experience_years"],
        "Education": ", ".join(helpers.from_json(r["education"])),
        "Certifications": ", ".join(helpers.from_json(r["certifications"])),
        "Duplicate": bool(r["is_duplicate"]),
    } for r in resumes])

    col1, col2, col3 = st.columns(3)
    skill_query = col1.text_input("Filter by skill (comma separated)")
    min_exp = col2.number_input("Minimum experience (years)", min_value=0.0, value=0.0, step=0.5)
    hide_dupes = col3.checkbox("Hide duplicates", value=True)

    filtered = df.copy()
    if skill_query.strip():
        wanted = [s.strip().lower() for s in skill_query.split(",") if s.strip()]
        filtered = filtered[filtered["Skills"].str.lower().apply(lambda s: all(w in s for w in wanted))]
    filtered = filtered[filtered["Experience (yrs)"] >= min_exp]
    if hide_dupes:
        filtered = filtered[~filtered["Duplicate"]]

    st.write(f"**{len(filtered)}** candidate(s) match your filters.")
    st.dataframe(filtered.drop(columns=["resume_id"]), use_container_width=True, hide_index=True)

    st.divider()
    st.subheader("Candidate Profile Viewer")
    if not filtered.empty:
        selected_id = st.selectbox(
            "Select a candidate to view full profile",
            filtered["resume_id"].tolist(),
            format_func=lambda rid: df.loc[df["resume_id"] == rid, "Name"].values[0],
        )
        resume_row = next(r for r in resumes if r["resume_id"] == selected_id)
        with st.container(border=True):
            st.markdown(f"### {resume_row['name']}")
            st.write(f"📧 {resume_row['email']}  ·  📱 {resume_row['phone']}")
            st.write(f"🔗 {resume_row['linkedin'] or '—'}  ·  💻 {resume_row['github'] or '—'}")
            st.write(f"**Experience:** {resume_row['experience_years']} years")
            st.write(f"**Skills:** {', '.join(helpers.from_json(resume_row['skills']))}")
            st.write(f"**Education:** {', '.join(helpers.from_json(resume_row['education']))}")
            st.write(f"**Certifications:** {', '.join(helpers.from_json(resume_row['certifications'])) or '—'}")
            st.write(f"**Projects:** {', '.join(helpers.from_json(resume_row['projects'])) or '—'}")
            st.write(f"**Career Objective:** {resume_row['career_objective'] or '—'}")

            candidate_ats = db.execute(
                """SELECT ar.*, jd.title FROM ats_results ar
                   JOIN job_descriptions jd ON ar.jd_id = jd.jd_id
                   WHERE ar.resume_id = ? ORDER BY ar.final_score DESC""",
                (selected_id,), fetch="all",
            )
            if candidate_ats:
                st.markdown("**ATS Match History**")
                for a in candidate_ats:
                    st.write(f"- {a['title']}: **{a['final_score']}/100** ({a['status']})")


# ----------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------
def main():
    if st.session_state.user is None:
        login_screen()
        return

    if not auth.is_session_valid(st.session_state.login_time):
        st.warning("Session expired. Please log in again.")
        logout()
        return

    user = st.session_state.user
    with st.sidebar:
        st.markdown(f"### 👤 {user['full_name'] or user['username']}")
        st.caption(f"Role: {user['role'].title()}")
        page = st.radio(
            "Navigate",
            [
                "📤 Upload Resumes",
                "🧾 Job Descriptions",
                "🎯 ATS Matching",
                "🏆 Ranking & Recommendations",
                "🔍 Search Candidates",
                "📊 Dashboard",
            ],
        )
        st.divider()
        if st.button("Logout", use_container_width=True):
            logout()

    pages = {
        "📤 Upload Resumes": page_upload_resumes,
        "🧾 Job Descriptions": page_job_descriptions,
        "🎯 ATS Matching": page_ats_matching,
        "🏆 Ranking & Recommendations": page_ranking_recommendations,
        "🔍 Search Candidates": page_search_candidates,
        "📊 Dashboard": page_dashboard,
    }
    pages[page]()


if __name__ == "__main__":
    main()
