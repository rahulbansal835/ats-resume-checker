"""
ATS Resume Checker — Streamlit entry point
--------------------------------------------
Upload a resume + paste a job description, get an ATS compatibility
score, a keyword gap report, and AI-generated improvement suggestions.

Run locally:
    streamlit run app.py
"""

from dotenv import load_dotenv

load_dotenv()

import streamlit as st

from src.resume_parser import parse_resume
from src.jd_parser import extract_jd_keywords
from src.ats_scorer import score_resume
from src.ai_suggestions import get_ai_suggestions
from src.internship_finder import build_internship_links
from src.mock_interview import evaluate_interview_answers, generate_interview_questions

st.set_page_config(
    page_title="ATS Resume Checker",
    page_icon="📄",
    layout="wide",
)

st.title("📄 ATS Resume Checker")
st.caption("Upload your resume, paste a job description, and get an instant ATS score + skill-gap suggestions.")

# ----------------------------------------------------------------------
# Sidebar — inputs
# ----------------------------------------------------------------------
with st.sidebar:
    st.header("1. Upload Resume")
    resume_file = st.file_uploader(
        "PDF or DOCX", type=["pdf", "docx"], accept_multiple_files=False
    )

    st.header("2. Paste Job Description")
    jd_text = st.text_area("Job description", height=250, placeholder="Paste the JD here...")

    run_button = st.button("🔍 Analyze Resume", type="primary", use_container_width=True)

# ----------------------------------------------------------------------
# Main panel — results
# ----------------------------------------------------------------------
if run_button:
    if not resume_file:
        st.error("Please upload a resume file.")
        st.stop()
    if not jd_text.strip():
        st.error("Please paste a job description.")
        st.stop()

    with st.spinner("Parsing resume..."):
        resume_data = parse_resume(resume_file)

    with st.spinner("Extracting job description keywords..."):
        jd_keywords = extract_jd_keywords(jd_text)

    with st.spinner("Scoring resume against ATS rules..."):
        score_report = score_resume(resume_data, jd_keywords)

    with st.spinner("Asking OpenAI for personalized suggestions..."):
        suggestions = get_ai_suggestions(
            resume_data["raw_text"], jd_text, score_report["missing_keywords"]
        )

    # Persisted so results (and the mock interview below) survive reruns
    # triggered by later widgets, since only this button click sets
    # run_button True — every other interaction on the page reruns the
    # script with run_button False again. Suggestions are computed once
    # here rather than on every rerun to avoid repeat API calls.
    st.session_state["analysis"] = {
        "resume_data": resume_data,
        "jd_text": jd_text,
        "jd_keywords": jd_keywords,
        "score_report": score_report,
        "suggestions": suggestions,
    }
    st.session_state.pop("interview_questions", None)
    st.session_state.pop("interview_feedback", None)

if "analysis" in st.session_state:
    resume_data = st.session_state["analysis"]["resume_data"]
    jd_text = st.session_state["analysis"]["jd_text"]
    jd_keywords = st.session_state["analysis"]["jd_keywords"]
    score_report = st.session_state["analysis"]["score_report"]

    col1, col2 = st.columns([1, 2])

    with col1:
        st.metric("ATS Score", f"{score_report['overall_score']}/100")
        st.progress(score_report["overall_score"] / 100)

        st.subheader("Formatting Checks")
        for check, passed in score_report["formatting_checks"].items():
            icon = "✅" if passed else "⚠️"
            st.write(f"{icon} {check}")

    with col2:
        st.subheader("Keyword Match")
        st.write(f"Matched **{len(score_report['matched_keywords'])}** of "
                  f"**{len(jd_keywords)}** JD keywords.")

        missing = score_report["missing_keywords"]
        if missing:
            st.warning("Missing keywords: " + ", ".join(missing))
        else:
            st.success("Great keyword coverage!")

    st.divider()
    st.subheader("🔗 Relevant Internships")
    matched_keywords = score_report["matched_keywords"]
    if matched_keywords:
        internship_links = build_internship_links(matched_keywords)
        st.write("Based on the skills your resume already matches, search live internship listings on LinkedIn:")
        for entry in internship_links["per_skill"]:
            st.markdown(f"- [{entry['skill'].title()} internships]({entry['url']})")
        if internship_links["combined_url"]:
            st.markdown(f"**[Search all matched skills together]({internship_links['combined_url']})**")
    else:
        st.info("No matched skills yet to base internship search on — improve keyword coverage above first.")

    st.divider()
    st.subheader("🤖 AI-Powered Suggestions")
    st.markdown(st.session_state["analysis"]["suggestions"])

    st.divider()
    st.subheader("🎤 Mock Interview Practice")

    if st.session_state.get("interview_questions") is None:
        if st.button("Start Mock Interview"):
            with st.spinner("Generating personalized interview questions..."):
                questions = generate_interview_questions(
                    resume_data["raw_text"],
                    jd_text,
                    score_report["matched_keywords"],
                    missing,
                )
            if questions is None:
                st.warning(
                    "⚠️ `OPENAI_API_KEY` is not set. Add it to your `.env` file "
                    "to enable the mock interview."
                )
            else:
                st.session_state["interview_questions"] = questions
                st.rerun()
    else:
        questions = st.session_state["interview_questions"]
        with st.form("interview_form"):
            answers = []
            for i, question in enumerate(questions):
                st.markdown(f"**Q{i + 1}. {question}**")
                answer = st.text_area(
                    f"Your answer to Q{i + 1}", key=f"interview_answer_{i}", height=100
                )
                answers.append(answer)
            submitted = st.form_submit_button("Submit Answers for Feedback")

        if submitted:
            with st.spinner("Reviewing your answers..."):
                feedback = evaluate_interview_answers(
                    questions, answers, resume_data["raw_text"], jd_text
                )
            st.session_state["interview_feedback"] = feedback

        if st.session_state.get("interview_feedback"):
            st.divider()
            st.markdown(st.session_state["interview_feedback"])

else:
    st.info("Upload a resume and paste a job description in the sidebar, then click **Analyze Resume**.")
