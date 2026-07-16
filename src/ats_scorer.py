"""
ats_scorer.py
-------------
Rule-based ATS compatibility scoring. Deliberately explainable (no
black-box model) so the UI can show *why* a resume scored the way it did.

Scoring breakdown (out of 100):
- 60 pts: keyword match against JD
- 25 pts: section completeness (skills/experience/education present)
- 15 pts: formatting checks (length, bullet usage, no obvious red flags)

TODO (for Claude Code to build out):
- Detect tables/columns/images that break real ATS parsers (needs raw
  PDF layout info, not just extracted text)
- Check for a standard, parseable file name
- Penalize excessive graphics/icons if detectable
- Add a "seniority match" heuristic (years of experience vs JD ask)
"""

from __future__ import annotations
from typing import Any


def score_resume(resume_data: dict[str, Any], jd_keywords: list[str]) -> dict[str, Any]:
    raw_text_lower = resume_data["raw_text"].lower()

    matched = [kw for kw in jd_keywords if kw in raw_text_lower]
    missing = [kw for kw in jd_keywords if kw not in raw_text_lower]

    keyword_score = _score_keywords(matched, jd_keywords)
    section_score, formatting_checks = _score_sections_and_formatting(resume_data)

    overall_score = round(keyword_score + section_score)

    return {
        "overall_score": min(overall_score, 100),
        "matched_keywords": matched,
        "missing_keywords": missing,
        "formatting_checks": formatting_checks,
    }


def _score_keywords(matched: list[str], jd_keywords: list[str]) -> float:
    if not jd_keywords:
        return 60.0  # no keywords to check against; don't penalize
    return 60.0 * (len(matched) / len(jd_keywords))


def _score_sections_and_formatting(resume_data: dict[str, Any]) -> tuple[float, dict[str, bool]]:
    sections = resume_data["sections"]
    word_count = resume_data["word_count"]

    has_skills = bool(sections.get("skills"))
    has_experience = bool(sections.get("experience"))
    has_education = bool(sections.get("education"))

    section_score = 25.0 * (
        sum([has_skills, has_experience, has_education]) / 3
    )

    formatting_checks = {
        "Has a Skills section": has_skills,
        "Has an Experience section": has_experience,
        "Has an Education section": has_education,
        "Reasonable length (200-1000 words)": 200 <= word_count <= 1000,
        "Not excessively short (< 100 words)": word_count >= 100,
    }

    formatting_score = 15.0 * (sum(formatting_checks.values()) / len(formatting_checks))

    return section_score + formatting_score, formatting_checks
