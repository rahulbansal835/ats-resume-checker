from src.jd_parser import extract_jd_keywords


def test_extracts_known_skills():
    jd = "We need a Python developer with experience in Docker and AWS."
    keywords = extract_jd_keywords(jd)
    assert "python" in keywords
    assert "docker" in keywords
    assert "aws" in keywords


def test_empty_jd_returns_empty_list():
    assert extract_jd_keywords("") == []
