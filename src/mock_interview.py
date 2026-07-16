"""
mock_interview.py
------------------
Generates a short, personalized mock-interview question set from the
resume + JD + skill-gap analysis, then reviews the student's written
answers and gives overall feedback.

Requires OPENAI_API_KEY to be set (see .env.example).

TODO (for Claude Code to build out):
- Score each answer individually instead of one overall review
- Let the student pick interview type (behavioral vs technical) or
  difficulty level
- Support voice input/output for a more realistic practice session
"""

from __future__ import annotations
import json
import os

from openai import OpenAI

MODEL = "gpt-4o-mini"
NUM_QUESTIONS = 5

QUESTION_SYSTEM_PROMPT = """You are an experienced technical interviewer. \
Given a student's resume, a job description, and their matched/missing \
skills for that role, write a short mock interview question set: a mix of \
behavioral and technical questions, weighted toward probing their weakest \
gaps and their strongest matched skills. \
Return ONLY a JSON object of the form {"questions": ["...", "...", ...]} \
with exactly %d questions, no other keys, no markdown fences.""" % NUM_QUESTIONS

FEEDBACK_SYSTEM_PROMPT = """You are an expert interview coach reviewing a \
student's mock interview answers for a specific job. Be specific and \
actionable, referencing their actual answers. Keep your response under \
350 words, formatted as markdown with these sections: **Overall \
Impression**, **Strongest Answers**, **Areas to Improve**."""


def _client_or_none() -> OpenAI | None:
    api_key = os.environ.get("OPENAI_API_KEY")
    return OpenAI(api_key=api_key) if api_key else None


def generate_interview_questions(
    resume_text: str, jd_text: str, matched_keywords: list[str], missing_keywords: list[str]
) -> list[str] | None:
    client = _client_or_none()
    if client is None:
        return None

    user_prompt = f"""Resume:
---
{resume_text[:6000]}
---

Job description:
---
{jd_text[:4000]}
---

Skills the resume already matches: {', '.join(matched_keywords) or 'none'}
Skills the resume is missing: {', '.join(missing_keywords) or 'none'}

Write the mock interview question set now."""

    response = client.chat.completions.create(
        model=MODEL,
        max_tokens=600,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": QUESTION_SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
    )

    try:
        parsed = json.loads(response.choices[0].message.content)
        questions = [str(q).strip() for q in parsed["questions"] if str(q).strip()]
    except (json.JSONDecodeError, KeyError, TypeError):
        questions = []

    return questions or None


def evaluate_interview_answers(
    questions: list[str], answers: list[str], resume_text: str, jd_text: str
) -> str:
    client = _client_or_none()
    if client is None:
        return (
            "⚠️ `OPENAI_API_KEY` is not set. Add it to your `.env` file "
            "to enable interview feedback."
        )

    qa_pairs = "\n\n".join(
        f"Q{i + 1}: {q}\nA{i + 1}: {a or '(no answer given)'}"
        for i, (q, a) in enumerate(zip(questions, answers))
    )

    user_prompt = f"""Job description:
---
{jd_text[:4000]}
---

Mock interview transcript:
---
{qa_pairs}
---

Give the student feedback on this mock interview."""

    response = client.chat.completions.create(
        model=MODEL,
        max_tokens=800,
        messages=[
            {"role": "system", "content": FEEDBACK_SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
    )

    return response.choices[0].message.content
