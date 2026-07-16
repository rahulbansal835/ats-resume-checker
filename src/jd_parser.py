"""
jd_parser.py
------------
Extracts the important skill/requirement keywords from a pasted job
description so they can be matched against the resume.

TODO (for Claude Code to build out):
- Swap the static SKILL_VOCAB for a proper skills taxonomy / embeddings
  match (e.g. ESCO skills dataset, or a spaCy phrase matcher)
- Weight keywords by frequency / "required" vs "nice to have" sections
- Deduplicate near-synonyms (e.g. "JS" vs "JavaScript")
"""

from __future__ import annotations
import re

# Starter vocabulary — expand this a lot, or replace with a real skills
# database / NER model. Keep lowercase.
SKILL_VOCAB = [
    "python", "java", "javascript", "typescript", "sql", "nosql",
    "react", "node.js", "django", "flask", "fastapi", "streamlit",
    "aws", "azure", "gcp", "docker", "kubernetes", "ci/cd",
    "machine learning", "deep learning", "nlp", "generative ai",
    "llm", "pytorch", "tensorflow", "pandas", "numpy",
    "git", "rest api", "graphql", "microservices",
    "agile", "scrum", "cybersecurity", "blockchain", "fintech",
    "data structures", "algorithms", "system design",
]

STOPWORDS = {"and", "or", "the", "a", "an", "of", "to", "in", "with", "for"}


def extract_jd_keywords(jd_text: str) -> list[str]:
    """
    Returns a de-duplicated list of skill keywords found in the JD text.
    """
    text_lower = jd_text.lower()
    found = set()

    for skill in SKILL_VOCAB:
        if re.search(rf"\b{re.escape(skill)}\b", text_lower):
            found.add(skill)

    # naive fallback: also grab capitalized multi-word phrases (proper
    # nouns / tools JD authors often bold or capitalize), e.g. "Salesforce"
    for match in re.findall(r"\b[A-Z][a-zA-Z0-9+.#]{2,}\b", jd_text):
        word = match.lower()
        if word not in STOPWORDS and len(word) > 2:
            found.add(word)

    return sorted(found)
