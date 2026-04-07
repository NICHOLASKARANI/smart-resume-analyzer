import streamlit as st
import subprocess
import sys
import os

# Download spaCy model at startup (for deployment)
try:
    import spacy
    try:
        nlp = spacy.load("en_core_web_sm")
    except OSError:
        # Download the model if not present
        subprocess.check_call([sys.executable, "-m", "spacy", "download", "en_core_web_sm"])
        nlp = spacy.load("en_core_web_sm")
except Exception as e:
    st.error(f"Error loading spaCy: {e}")
    st.stop()

from utils.extractor import extract_text
from utils.matcher import analyze_resume, analyze_with_job_description
from utils.keywords import ROLE_KEYWORDS

st.set_page_config(page_title="Smart Resume Analyzer", layout="wide")
st.title("🎯 Smart Resume Analyzer")
st.markdown("Upload your resume and analyze against job requirements")

uploaded_file = st.file_uploader("Upload Resume (PDF/DOCX/TXT)", type=["pdf", "docx", "txt"])
mode = st.radio("Mode:", ["Predefined Role", "Job Description Upload"])

if mode == "Predefined Role":
    selected_role = st.selectbox("Select Role", list(ROLE_KEYWORDS.keys()))
else:
    job_desc = st.text_area("Paste Job Description", height=200)

if st.button("Analyze") and uploaded_file:
    with st.spinner("Processing..."):
        text = extract_text(uploaded_file)
        if mode == "Predefined Role":
            score, found, missing = analyze_resume(text, selected_role)
            st.metric("Match Score", f"{score:.1f}%")
            st.write("✅ Found:", ", ".join(found[:10]))
            st.write("❌ Missing:", ", ".join(missing[:10]))
        else:
            result = analyze_with_job_description(text, job_desc)
            st.metric("Combined Score", f"{result['combined_score']:.1f}%")
            st.write("Missing Keywords:", ", ".join(result['missing_keywords'][:10]))

# Footer
st.markdown("---")
st.markdown("Made with ❤️ using Streamlit & spaCy")