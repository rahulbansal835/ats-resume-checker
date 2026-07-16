"""
resume_parser.py
-----------------
Extracts raw text and rough sections (skills, experience, education)
from an uploaded resume file (PDF or DOCX).

TODO (for Claude Code to build out):
- Improve section detection (currently naive heading-keyword search)
- Handle multi-column PDF layouts (pdfplumber can mis-order these)
- Extract contact info (email, phone) for completeness checks
- Detect embedded images/tables that break real ATS parsers
"""

from __future__ import annotations
import io
import re
from typing import Any

import pdfplumber
import docx  # python-docx


SECTION_HEADERS = {
    "skills": ["skills", "technical skills", "core competencies"],
    "experience": ["experience", "work experience", "employment history"],
    "education": ["education", "academic background"],
    "projects": ["projects", "personal projects"],
}


def parse_resume(uploaded_file) -> dict[str, Any]:
    """
    Entry point. Accepts a Streamlit UploadedFile (or any file-like object
    with a .name attribute) and returns a dict with raw text + sections.
    """
    filename = uploaded_file.name.lower()

    if filename.endswith(".pdf"):
        raw_text = _extract_pdf_text(uploaded_file)
    elif filename.endswith(".docx"):
        raw_text = _extract_docx_text(uploaded_file)
    else:
        raise ValueError("Unsupported file type. Please upload a PDF or DOCX.")

    sections = _split_into_sections(raw_text)

    return {
        "raw_text": raw_text,
        "sections": sections,
        "word_count": len(raw_text.split()),
    }


def _extract_pdf_text(uploaded_file) -> str:
    text_chunks = []
    with pdfplumber.open(io.BytesIO(uploaded_file.read())) as pdf:
        for page in pdf.pages:
            text_chunks.append(page.extract_text() or "")
    return "\n".join(text_chunks)


def _extract_docx_text(uploaded_file) -> str:
    document = docx.Document(io.BytesIO(uploaded_file.read()))
    return "\n".join(p.text for p in document.paragraphs)


def _split_into_sections(raw_text: str) -> dict[str, str]:
    """
    Naive section splitter: scans line-by-line, treats a line matching a
    known header keyword as the start of a new section.
    Replace with a more robust approach (e.g. font-size-based headers
    from PDF metadata) if time allows.
    """
    lines = raw_text.split("\n")
    sections: dict[str, list[str]] = {key: [] for key in SECTION_HEADERS}
    current_section = None

    for line in lines:
        clean_line = line.strip().lower()
        matched = False
        for section, keywords in SECTION_HEADERS.items():
            if any(re.fullmatch(rf"{kw}s?", clean_line) for kw in keywords):
                current_section = section
                matched = True
                break
        if matched:
            continue
        if current_section:
            sections[current_section].append(line)

    return {key: "\n".join(val).strip() for key, val in sections.items()}
