import re
from groq import Groq

client = Groq()

RESUME_KEYWORDS = [
    "experience", "education", "skills", "projects",
    "certifications", "work experience", "internship"
]

def heuristic_resume_check(text: str) -> bool:
    text_lower = text.lower()

    keyword_hits = sum(1 for k in RESUME_KEYWORDS if k in text_lower)

    email_found = bool(re.search(r"\S+@\S+\.\S+", text))
    phone_found = bool(re.search(r"\+?\d[\d\s\-]{8,}", text))

    return keyword_hits >= 2 and (email_found or phone_found)


def ai_resume_check(text: str) -> bool:
    prompt = f"""
You are a strict document classifier.

Decide whether the following text is a PROFESSIONAL RESUME / CV.

Rules:
- Output ONLY `YES` or `NO`
- Academic papers, notices, books, essays = NO

Document:
{text[:3000]}
"""

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
        temperature=0
    )

    verdict = response.choices[0].message.content.strip()
    return verdict == "YES"


def is_valid_resume(text: str) -> bool:
    if not heuristic_resume_check(text):
        return False
    return ai_resume_check(text)
