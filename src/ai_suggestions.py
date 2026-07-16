"""
ai_suggestions.py
------------------
Sends the resume text + job description to an LLM and asks for
personalized, actionable improvement suggestions (not just a keyword
dump — this is the differentiator vs a plain ATS keyword matcher).

Requires OPENAI_API_KEY to be set (see .env.example).

TODO (for Claude Code to build out):
- Cache responses per (resume_hash, jd_hash) to avoid re-billing on
  repeated clicks during a demo
- Stream the response into the Streamlit UI instead of blocking
- Add a second call that rewrites 2-3 weak bullet points as examples
"""

from __future__ import annotations
import os

from openai import OpenAI

MODEL = "gpt-4o-mini"

SYSTEM_PROMPT = """You are an expert career coach and technical recruiter \
helping a student improve their resume for a specific job. Be specific and \
actionable — reference their actual resume content, not generic advice. \
Keep your response under 300 words, formatted as markdown with these \
sections: **Missing Skills to Add**, **Suggested Rewrites** (1-2 concrete \
before/after bullet point examples), and **Quick Wins**."""


def get_ai_suggestions(resume_text: str, jd_text: str, missing_keywords: list[str]) -> str:
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        return (
            "⚠️ `OPENAI_API_KEY` is not set. Add it to your `.env` file "
            "to enable AI-powered suggestions."
        )

    client = OpenAI(api_key=api_key)

    user_prompt = f"""Here is a student's resume:
---
{resume_text[:6000]}
---

Here is the job description they're applying to:
---
{jd_text[:4000]}
---

Keywords from the JD that are missing from the resume: {', '.join(missing_keywords) or 'none'}

Give me specific, actionable suggestions to improve this resume for this role."""

    response = client.chat.completions.create(
        model=MODEL,
        max_tokens=1000,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
    )

    return response.choices[0].message.content
