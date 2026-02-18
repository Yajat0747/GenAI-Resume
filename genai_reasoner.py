import os
import json
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def generate_insights(resume_text: str, job_description: str) -> dict:
    """
    STRICT resume evaluation engine.
    LLM provides CATEGORY SCORES ONLY.
    Final score & decision are computed deterministically.
    """

    prompt = f"""
You are a STRICT senior hiring manager at a top-tier company.

STRICT RULES (NON-NEGOTIABLE):
- Evaluate the resume strictly and exclusively against the provided job description.
- Assign scores ONLY for individual categories.
- Do NOT calculate TOTAL SCORE.
- Do NOT decide final outcome.
- If the score is above 60 then give 5 interview questions to test knowledge. 
- Maintain a critical, company-first mindset.
- Do NOT infer, assume, extrapolate, or hallucinate.
- Missing required or core skills must penalize scores but also give room for learning.
- Be blunt, direct, and professional.
- OUTPUT MUST BE VALID JSON ONLY. NO EXTRA TEXT.

JSON SCHEMA (FOLLOW EXACTLY):

{{
  "job_fit_summary": "string (2–3 blunt lines)",
  "required_skills_match": number,     // 0–40
  "experience_relevance": number,      // 0–30
  "tools_and_tech_match": number,      // 0–20
  "resume_clarity": number,            // 0–10
  "missing_required_skills": ["string"],
  "red_flags_and_weaknesses": ["string"]
}}

JOB DESCRIPTION:
{job_description}

CANDIDATE RESUME:
{resume_text}
"""

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        temperature=0.1,
        max_tokens=700,
        messages=[
            {"role": "system", "content": "You are a strict hiring evaluator that outputs only valid JSON."},
            {"role": "user", "content": prompt}
        ],
    )

    raw_output = response.choices[0].message.content.strip()

    try:
        parsed = json.loads(raw_output)

        # 🔒 HARD SCORE CAPS (LLM CANNOT CHEAT)
        parsed["required_skills_match"] = min(parsed["required_skills_match"], 40)
        parsed["experience_relevance"] = min(parsed["experience_relevance"], 30)
        parsed["tools_and_tech_match"] = min(parsed["tools_and_tech_match"], 20)
        parsed["resume_clarity"] = min(parsed["resume_clarity"], 10)

        return parsed

    except Exception:
        # Absolute fail-safe
        return {
            "job_fit_summary": "Evaluation failed due to invalid AI output.",
            "required_skills_match": 0,
            "experience_relevance": 0,
            "tools_and_tech_match": 0,
            "resume_clarity": 0,
            "missing_required_skills": ["Unable to evaluate due to parsing failure"],
            "red_flags_and_weaknesses": ["AI output violated strict JSON rules"]
        }
