"""
internship_finder.py
---------------------
Turns the resume's matched skills into LinkedIn job-search links so the
student can jump straight to live internship listings for skills they
already have — no scraping, no LinkedIn API/login, just deep links into
LinkedIn's own search.

TODO (for Claude Code to build out):
- Let the student pick a location/remote filter before generating links
- Weight which skills to link by JD importance, not just match order
"""

from __future__ import annotations
from typing import Any
from urllib.parse import urlencode

LINKEDIN_JOBS_URL = "https://www.linkedin.com/jobs/search/"
INTERNSHIP_EXPERIENCE_LEVEL = "1"  # LinkedIn's f_E code for "Internship"
MAX_SKILL_LINKS = 5


def _search_link(keywords: str) -> str:
    params = {"keywords": keywords, "f_E": INTERNSHIP_EXPERIENCE_LEVEL}
    return f"{LINKEDIN_JOBS_URL}?{urlencode(params)}"


def build_internship_links(matched_keywords: list[str]) -> dict[str, Any]:
    top_skills = matched_keywords[:MAX_SKILL_LINKS]

    per_skill = [
        {"skill": skill, "url": _search_link(f"{skill} intern")}
        for skill in top_skills
    ]

    combined_url = (
        _search_link(" ".join(top_skills) + " intern") if top_skills else None
    )

    return {"per_skill": per_skill, "combined_url": combined_url}
