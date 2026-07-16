# ATS Resume Checker

A Streamlit app that scores a student's resume against a job description
using ATS-style rule-based checks, then uses OpenAI to give personalized,
actionable improvement suggestions (missing skills, bullet rewrites, quick wins)
and run an AI-powered mock interview for the role.

## Project structure

```
ats-resume-checker/
├── app.py                  # Streamlit UI — entry point
├── src/
│   ├── resume_parser.py    # PDF/DOCX text + section extraction
│   ├── jd_parser.py        # Job description keyword extraction
│   ├── ats_scorer.py       # Rule-based ATS scoring (explainable)
│   ├── ai_suggestions.py   # OpenAI API call for personalized advice
│   ├── internship_finder.py # LinkedIn job-search links from matched skills
│   └── mock_interview.py   # OpenAI-generated mock interview Q&A + feedback
├── tests/
│   └── test_jd_parser.py
├── requirements.txt
├── .env.example
└── README.md
```

## Setup

```bash
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env              # then add your OPENAI_API_KEY
streamlit run app.py
```

## How it works

1. **Parse** — `resume_parser.py` pulls raw text out of an uploaded PDF/DOCX
   and does a naive split into Skills / Experience / Education sections.
2. **Extract** — `jd_parser.py` pulls skill keywords out of the pasted job
   description using a starter vocabulary list.
3. **Score** — `ats_scorer.py` combines keyword overlap (60%), section
   completeness (25%), and formatting checks (15%) into a 0-100 score.
4. **Recommend** — `internship_finder.py` turns the resume's top matched
   skills into LinkedIn job-search deep links (filtered to internship-level
   roles), so the student can jump straight to live listings for skills
   they already have.
5. **Suggest** — `ai_suggestions.py` sends the resume + JD + missing
   keywords to OpenAI, which returns specific rewrite suggestions —
   this is what makes it more than a keyword matcher.
6. **Practice** — `mock_interview.py` generates a personalized 5-question
   mock interview (mix of behavioral and technical, weighted toward the
   resume's matched/missing skills) from the resume + JD + skill-gap
   report, then reviews the student's written answers and returns
   structured feedback (Overall Impression / Strongest Answers / Areas
   to Improve).

## Roadmap / good next steps for Claude Code

- [ ] Replace the static `SKILL_VOCAB` in `jd_parser.py` with a real skills
      taxonomy or NER-based extraction
- [ ] Improve section detection using font-size/heading metadata from the
      PDF instead of plain-text keyword matching
- [ ] Detect ATS-breaking formatting (multi-column layouts, embedded
      tables/images, text boxes) — needs raw PDF layout, not just text
- [ ] Cache Claude responses per resume+JD hash to avoid repeat API calls
      during a live demo
- [ ] Add a "before/after" resume bullet rewriter as a second AI call
- [ ] Export the improved resume as a downloadable PDF
- [ ] Add a small skills-database lookup ("students who added X also
      needed Y") for the Startup/Open Innovation angle
- [ ] Score each mock interview answer individually instead of one
      overall review
- [ ] Let the student pick interview type (behavioral vs technical) or
      difficulty level before starting
- [ ] Support voice input/output for a more realistic mock interview
      practice session

## Hackathon notes

Built for Unstop's Generative AI / Startup Innovation track. See the
accompanying presentation for the pitch, architecture, and tools used.
