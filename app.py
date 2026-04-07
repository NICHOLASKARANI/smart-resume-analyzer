# Auto-download spaCy model if not present (for deployment)
import subprocess
import sys
import os

try:
    import spacy
    try:
        nlp = spacy.load("en_core_web_sm")
    except:
        # Download the model if not found
        subprocess.check_call([sys.executable, "-m", "spacy", "download", "en_core_web_sm"])
        nlp = spacy.load("en_core_web_sm")
except:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "spacy"])
    subprocess.check_call([sys.executable, "-m", "spacy", "download", "en_core_web_sm"])

import streamlit as st
from utils.extractor import extract_text
from utils.matcher import analyze_resume, analyze_with_job_description
from utils.keywords import ROLE_KEYWORDS

# Page configuration
st.set_page_config(
    page_title="Smart Resume Analyzer",
    page_icon="🎯",
    layout="wide"
)

# Custom CSS
st.markdown("""
    <style>
    .stButton > button {
        width: 100%;
        background-color: #FF4B4B;
        color: white;
        font-size: 18px;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 15px;
        border-radius: 10px;
        text-align: center;
    }
    </style>
""", unsafe_allow_html=True)

# Title and description
st.title("🎯 Smart Resume Analyzer with AI Semantic Matching")
st.markdown("Upload your resume and either **select a role** or **paste a job description** for dynamic analysis.")
st.markdown("---")

# File uploader
uploaded_file = st.file_uploader("📄 Upload your resume (PDF/DOCX/TXT)", type=["pdf", "docx", "txt"])

# Analysis mode
mode = st.radio("Analysis Mode:", ["📋 Predefined Role", "📝 Job Description Upload"], horizontal=True)

job_description_text = None
selected_role = None

if mode == "📋 Predefined Role":
    selected_role = st.selectbox("Select target job role", list(ROLE_KEYWORDS.keys()))
    st.info(f"📊 Role keywords: {len(ROLE_KEYWORDS[selected_role])} skills to match")
else:
    job_description_text = st.text_area("📝 Paste the job description here:", height=250, 
                                         placeholder="Paste the full job description here...")
    if job_description_text:
        st.info(f"📊 JD length: {len(job_description_text)} characters")

# Analyze button
col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    analyze_button = st.button("🔍 Analyze Resume", type="primary", use_container_width=True)

if analyze_button and uploaded_file:
    with st.spinner("🔄 Processing your resume... This may take a few seconds."):
        try:
            # Extract text from resume
            resume_text = extract_text(uploaded_file)
            
            if not resume_text.strip():
                st.error("❌ Could not extract text from file. Please check the file format.")
            else:
                st.success("✅ Resume extracted successfully!")
                
                # Show resume preview
                with st.expander("📄 Resume Preview (first 500 characters)"):
                    st.text(resume_text[:500])
                
                st.markdown("---")
                
                # Analysis based on mode
                if mode == "📋 Predefined Role" and selected_role:
                    score, found, missing = analyze_resume(resume_text, selected_role)
                    
                    # Metrics
                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.metric("🎯 Match Score", f"{score:.1f}%")
                    with col2:
                        st.metric("✅ Keywords Found", len(found))
                    with col3:
                        st.metric("❌ Missing Skills", len(missing))
                    with col4:
                        st.metric("📊 Total Keywords", len(ROLE_KEYWORDS[selected_role]))
                    
                    # Progress bar
                    st.progress(int(score))
                    
                    # Results columns
                    colA, colB = st.columns(2)
                    with colA:
                        st.subheader("✅ Keywords Found")
                        if found:
                            st.success(", ".join(found))
                        else:
                            st.warning("No keywords found")
                    
                    with colB:
                        st.subheader("❌ Missing Skills")
                        if missing:
                            st.error(", ".join(missing[:15]))
                            if len(missing) > 15:
                                st.caption(f"... and {len(missing) - 15} more")
                        else:
                            st.success("None - Perfect match!")
                    
                    # Actionable improvements
                    if missing:
                        st.subheader("📌 Actionable Improvements")
                        for skill in missing[:10]:
                            st.markdown(f"- Add **{skill}** to your skills section")
                
                elif mode == "📝 Job Description Upload" and job_description_text:
                    result = analyze_with_job_description(resume_text, job_description_text)
                    
                    # Metrics
                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.metric("🎯 Combined Score", f"{result['combined_score']:.1f}%")
                    with col2:
                        st.metric("📝 Keyword Match", f"{result['keyword_score']:.1f}%")
                    with col3:
                        st.metric("🧠 Semantic Match", f"{result['semantic_score']:.1f}%")
                    with col4:
                        st.metric("🔑 JD Keywords", len(result['all_jd_keywords']))
                    
                    # Progress bar
                    st.progress(int(result['combined_score']))
                    
                    # Tabs for detailed results
                    tab1, tab2, tab3 = st.tabs(["✅ Found Keywords", "❌ Missing Keywords", "📊 JD Keywords"])
                    
                    with tab1:
                        if result['found_keywords']:
                            st.success(", ".join(result['found_keywords']))
                        else:
                            st.warning("No keywords from JD found in your resume")
                    
                    with tab2:
                        if result['missing_keywords']:
                            st.error("These keywords from the job description are missing in your resume:")
                            for kw in result['missing_keywords'][:15]:
                                st.markdown(f"- {kw}")
                        else:
                            st.success("All key terms found! Great job!")
                    
                    with tab3:
                        st.info("Top keywords extracted from job description:")
                        st.code(", ".join(result['all_jd_keywords']))
                    
                    # AI Semantic Insight
                    st.subheader("🧠 AI Semantic Insight")
                    if result['semantic_score'] > 70:
                        st.success("✅ Your resume content is semantically very similar to the job description!")
                    elif result['semantic_score'] > 40:
                        st.info("ℹ️ Moderate semantic alignment. Consider using more terminology from the JD.")
                    else:
                        st.error("⚠️ Low semantic similarity. Rewrite sections to match the job's language.")
                
                # Universal tips
                st.markdown("---")
                st.subheader("💡 Universal Resume Tips")
                tips_col1, tips_col2 = st.columns(2)
                with tips_col1:
                    st.markdown("""
                    - ✅ Use **action verbs** (developed, led, optimized)
                    - ✅ Quantify results (e.g., 'increased sales by 20%')
                    - ✅ Include a dedicated **Skills** section
                    """)
                with tips_col2:
                    st.markdown("""
                    - ✅ Mirror job description **exact phrases**
                    - ✅ Keep formatting simple for ATS parsing
                    - ✅ Tailor your resume for each application
                    """)
                    
        except Exception as e:
            st.error(f"❌ Error processing file: {str(e)}")
            st.info("Please make sure your file is not corrupted and try again.")

elif analyze_button and not uploaded_file:
    st.warning("⚠️ Please upload a resume first.")

# Footer
st.markdown("---")
st.markdown("""
    <div style='text-align: center; color: gray;'>
        Made with ❤️ using Streamlit, spaCy, and scikit-learn
    </div>
""", unsafe_allow_html=True)