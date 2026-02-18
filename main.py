from fastapi import FastAPI, UploadFile, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from genai_reasoner import generate_insights
from resume_validator import is_valid_resume
from embedding_matcher import calculate_similarity

import pdfplumber

app = FastAPI(title="Generative Resume Screening API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def extract_text_from_pdf(file: UploadFile) -> str:
    """
    Extracts text from uploaded PDF safely
    """
    text = ""
    try:
        with pdfplumber.open(file.file) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
    except Exception:
        return ""

    return text.strip()


def calculate_final_score(llm_scores: dict, similarity: float) -> dict:
    """
    Deterministic ATS-grade scoring logic
    """

    # Normalize embedding similarity (0–1 → 0–30)
    embedding_score = round(similarity * 30, 2)

    required = min(llm_scores["required_skills_match"], 40)
    experience = min(llm_scores["experience_relevance"], 30)
    tools = min(llm_scores["tools_and_tech_match"], 20)
    clarity = min(llm_scores["resume_clarity"], 10)

    llm_total = required + experience + tools + clarity

    # Weighted final score
    final_score = round((llm_total * 0.7) + embedding_score, 2)

    decision = "CONSIDER" if final_score >= 60 else "REJECT"

    return {
        "score_breakdown": {
            "required_skills_match": required,
            "experience_relevance": experience,
            "tools_and_tech_match": tools,
            "resume_clarity": clarity,
            "embedding_similarity": embedding_score,
            "total_score": final_score
        },
        "final_decision": decision
    }

# -----------------------------
# Health Check Endpoint
# -----------------------------
@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "service": "resume-screening-api"
    }


@app.post("/analyze")
async def analyze_resume(
    job_description: str = Form(...),
    resume: UploadFile = Form(...)
):
    # 1️⃣ Extract resume text
    resume_text = extract_text_from_pdf(resume)

    if not resume_text:
        raise HTTPException(
            status_code=400,
            detail="Unable to extract text from the uploaded PDF"
        )

    # 2️⃣ STRICT resume validation (HARD GATE)
    if not is_valid_resume(resume_text):
        return {
            "status": "rejected",
            "reason": "Uploaded document is not a valid professional resume"
        }

    try:
        # 3️⃣ GenAI qualitative evaluation
        llm_output = generate_insights(
            resume_text=resume_text,
            job_description=job_description
        )

        # 4️⃣ Embedding similarity (quantitative)
        similarity = calculate_similarity(resume_text, job_description)

        # 5️⃣ Deterministic scoring + decision
        final_result = calculate_final_score(llm_output, similarity)

        # 6️⃣ Interview logic (STRICT)
        if final_result["final_decision"] == "REJECT":
            interview_questions = "Not applicable – candidate rejected"
        else:
            interview_questions = [
                "Explain how you applied your core skills in a real production environment.",
                "Describe the most complex system you have worked on relevant to this role."
            ]

        return {
            "status": "success",
            "analysis": {
                "job_fit_summary": llm_output["job_fit_summary"],
                "score_breakdown": final_result["score_breakdown"],
                "missing_required_skills": llm_output["missing_required_skills"],
                "red_flags_and_weaknesses": llm_output["red_flags_and_weaknesses"],
                "interview_questions": interview_questions,
                "final_decision": final_result["final_decision"]
            }
        }

    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }
