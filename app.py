# app.py

import streamlit as st
from utils.extractor import extract_text
from utils.matcher import analyze_resume, analyze_with_job_description
from utils.keywords import ROLE_KEYWORDS

st.set_page_config(page_title="Smart Resume Analyzer", layout="wide")
st.title("🎯 Smart Resume Analyzer with AI Semantic Matching")
st.markdown("Upload your resume and either **select a role** or **paste a job description** for dynamic analysis.")

uploaded_file = st.file_uploader("📄 Upload your resume (PDF/DOCX)", type=["pdf", "docx"])

# Mode selection
mode = st.radio("Analysis Mode:", ["📋 Predefined Role", "📝 Job Description Upload"])

job_description_text = None
selected_role = None

if mode == "📋 Predefined Role":
    selected_role = st.selectbox("Select target job role", list(ROLE_KEYWORDS.keys()))
else:
    job_description_text = st.text_area("Paste the job description here:", height=250)
    if job_description_text:
        st.info(f"📊 JD length: {len(job_description_text)} characters")

if st.button("🔍 Analyze Resume", type="primary") and uploaded_file:
    with st.spinner("Processing..."):
        try:
            resume_text = extract_text(uploaded_file)
            if not resume_text.strip():
                st.error("Could not extract text. Please check file format.")
            else:
                st.success("✅ Resume extracted successfully!")
                
                # Show resume preview
                with st.expander("📄 Resume Preview (first 500 chars)"):
                    st.text(resume_text[:500])
                
                if mode == "📋 Predefined Role" and selected_role:
                    score, found, missing = analyze_resume(resume_text, selected_role)
                    
                    col1, col2, col3 = st.columns(3)
                    col1.metric("Match Score", f"{score:.1f}%")
                    col2.metric("Keywords Found", len(found))
                    col3.metric("Missing Skills", len(missing))
                    
                    colA, colB = st.columns(2)
                    with colA:
                        st.subheader("✅ Keywords Found")
                        st.write(", ".join(found) if found else "None")
                    with colB:
                        st.subheader("❌ Missing Skills")
                        st.write(", ".join(missing) if missing else "None - Perfect!")
                    
                    if missing:
                        st.subheader("📌 Actionable Improvements")
                        for skill in missing[:10]:
                            st.markdown(f"- Add **{skill}** to your skills section")
                
                elif mode == "📝 Job Description Upload" and job_description_text:
                    result = analyze_with_job_description(resume_text, job_description_text)
                    
                    col1, col2, col3, col4 = st.columns(4)
                    col1.metric("Combined Score", f"{result['combined_score']:.1f}%")
                    col2.metric("Keyword Match", f"{result['keyword_score']:.1f}%")
                    col3.metric("Semantic Match", f"{result['semantic_score']:.1f}%")
                    col4.metric("JD Keywords", len(result['all_jd_keywords']))
                    
                    # Progress bar for combined score
                    st.progress(int(result['combined_score']))
                    
                    tab1, tab2, tab3 = st.tabs(["✅ Found Keywords", "❌ Missing Keywords", "📊 JD Keywords"])
                    
                    with tab1:
                        st.write(", ".join(result['found_keywords']) if result['found_keywords'] else "None")
                    with tab2:
                        if result['missing_keywords']:
                            st.warning("These keywords from the JD are missing in your resume:")
                            for kw in result['missing_keywords'][:15]:
                                st.markdown(f"- {kw}")
                        else:
                            st.success("All key terms found!")
                    with tab3:
                        st.write("Top keywords extracted from job description:")
                        st.write(", ".join(result['all_jd_keywords']))
                    
                    # Semantic insight
                    st.subheader("🧠 AI Semantic Insight")
                    if result['semantic_score'] > 70:
                        st.success("Your resume content is semantically very similar to the job description!")
                    elif result['semantic_score'] > 40:
                        st.info("Moderate semantic alignment. Consider using more terminology from the JD.")
                    else:
                        st.error("Low semantic similarity. Rewrite sections to match the job's language.")
                
                # Common recommendations
                st.subheader("💡 Universal Resume Tips")
                st.markdown("""
                - ✅ Use **action verbs** (developed, led, optimized)
                - ✅ Quantify results (e.g., 'increased sales by 20%')
                - ✅ Include a dedicated **Skills** section
                - ✅ Mirror job description **exact phrases**
                - ✅ Keep formatting simple for ATS parsing
                """)
                
        except Exception as e:
            st.error(f"Error: {e}")

elif st.button("Analyze Resume") and not uploaded_file:
    st.warning("Please upload a resume first.")