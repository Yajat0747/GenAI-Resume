import streamlit as st
import requests

st.set_page_config(
    page_title="Strict Resume Screener",
    layout="centered"
)

st.title("Strict Resume Screening System")
st.markdown("Upload up to **10 resumes**. Each resume is evaluated strictly and ranked.")

job_desc = st.text_area("📌 Job Description", height=200)

resume_files = st.file_uploader(
    "📄 Upload Resumes (PDF – max 10)",
    type=["pdf"],
    accept_multiple_files=True
)

if st.button("Analyze & Rank Resumes"):
    if not job_desc or not resume_files:
        st.warning("Please provide a Job Description and at least one Resume.")
        st.stop()

    if len(resume_files) > 10:
        st.error("You can upload a maximum of 10 resumes.")
        st.stop()

    results = []

    with st.spinner("Analyzing resumes..."):
        for resume_file in resume_files:
            try:
                response = requests.post(
                    "http://127.0.0.1:8000/analyze",
                    data={"job_description": job_desc},
                    files={"resume": resume_file},
                    timeout=120
                )

                result = response.json()

                if result.get("status") == "success":
                    analysis = result["analysis"]
                    total_score = analysis["score_breakdown"]["total_score"]

                    results.append({
                        "name": resume_file.name,
                        "score": total_score,
                        "analysis": analysis
                    })
                else:
                    results.append({
                        "name": resume_file.name,
                        "score": 0,
                        "analysis": None,
                        "reason": result.get("reason", "Rejected")
                    })

            except Exception as e:
                results.append({
                    "name": resume_file.name,
                    "score": 0,
                    "analysis": None,
                    "reason": str(e)
                })

    # 🔢 SORT BY SCORE (DESCENDING)
    ranked = sorted(results, key=lambda x: x["score"], reverse=True)

    st.success("✅ Resume ranking completed")

    # 🏆 LEADERBOARD
    st.subheader("🏆 Resume Ranking (Best → Worst)")
    for idx, item in enumerate(ranked, start=1):
        st.markdown(
            f"### #{idx} — **{item['name']}**  \n"
            f"**Total Score:** {item['score']} / 100"
        )

    # 📄 DETAILED REPORTS
    for idx, item in enumerate(ranked, start=1):
        st.divider()
        st.subheader(f"📄 #{idx} — {item['name']}")

        if not item["analysis"]:
            st.error(f"❌ Rejected: {item.get('reason')}")
            continue

        analysis = item["analysis"]
        scores = analysis["score_breakdown"]

        st.write("### 🧠 Job Fit Summary")
        st.write(analysis["job_fit_summary"])

        st.write("### 📊 Score Breakdown")
        st.write(f"- Required Skills Match: {scores['required_skills_match']} / 40")
        st.write(f"- Experience Relevance: {scores['experience_relevance']} / 30")
        st.write(f"- Tools & Tech Match: {scores['tools_and_tech_match']} / 20")
        st.write(f"- Resume Clarity: {scores['resume_clarity']} / 10")
        st.write(f"- Embedding Similarity: {scores['embedding_similarity']} / 30")

        st.markdown(f"### 🧮 **Total Score: {scores['total_score']} / 100**")

        st.write("### ❌ Missing Required Skills")
        if analysis["missing_required_skills"]:
            for skill in analysis["missing_required_skills"]:
                st.write(f"- {skill}")
        else:
            st.write("None")

        st.write("### ⚠️ Red Flags & Weaknesses")
        if analysis["red_flags_and_weaknesses"]:
            for flag in analysis["red_flags_and_weaknesses"]:
                st.write(f"- {flag}")
        else:
            st.write("None")

        decision = analysis["final_decision"]
        if decision == "CONSIDER":
            st.success("✅ FINAL DECISION: CONSIDER")
        else:
            st.error("❌ FINAL DECISION: REJECT")
