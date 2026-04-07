import streamlit as st
import subprocess
import sys
import os
import re
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

st.set_page_config(page_title="Smart Resume Analyzer", layout="wide")
st.title("🎯 Smart Resume Analyzer")
st.markdown("Upload your resume and analyze against job requirements")

# Simple keyword extractor without spaCy (to avoid permission issues)
def simple_text_similarity(text1, text2):
    """Simple cosine similarity using word frequency"""
    vectorizer = CountVectorizer(stop_words='english', max_features=100)
    try:
        vectors = vectorizer.fit_transform([text1, text2])
        similarity = cosine_similarity(vectors[0:1], vectors[1:2])[0][0]
        return similarity * 100
    except:
        return 0

def extract_keywords_simple(text, top_n=20):
    """Extract keywords using frequency"""
    text = re.sub(r'[^a-zA-Z\s]', '', text.lower())
    vectorizer = CountVectorizer(stop_words='english', ngram_range=(1, 2), max_features=top_n)
    try:
        X = vectorizer.fit_transform([text])
        feature_names = vectorizer.get_feature_names_out()
        return list(feature_names)
    except:
        return []

from utils.extractor import extract_text
from utils.keywords import ROLE_KEYWORDS

uploaded_file = st.file_uploader("Upload Resume (PDF/DOCX/TXT)", type=["pdf", "docx", "txt"])
mode = st.radio("Mode:", ["Predefined Role", "Job Description Upload"])

if mode == "Predefined Role":
    selected_role = st.selectbox("Select Role", list(ROLE_KEYWORDS.keys()))
else:
    job_desc = st.text_area("Paste Job Description", height=200)

if st.button("Analyze") and uploaded_file:
    with st.spinner("Processing..."):
        try:
            resume_text = extract_text(uploaded_file)
            
            if mode == "Predefined Role":
                # Simple keyword matching for predefined roles
                role_keywords = ROLE_KEYWORDS.get(selected_role, [])
                resume_lower = resume_text.lower()
                found = [kw for kw in role_keywords if kw.lower() in resume_lower]
                score = (len(found) / len(role_keywords)) * 100 if role_keywords else 0
                missing = list(set(role_keywords) - set(found))
                
                st.metric("Match Score", f"{score:.1f}%")
                
                col1, col2 = st.columns(2)
                with col1:
                    st.subheader("✅ Found Keywords")
                    st.write(", ".join(found[:15]) if found else "None")
                with col2:
                    st.subheader("❌ Missing Skills")
                    st.write(", ".join(missing[:15]) if missing else "None - Perfect!")
                
                if missing:
                    st.subheader("📌 Actionable Improvements")
                    for skill in missing[:10]:
                        st.markdown(f"- Add **{skill}** to your skills section")
            
            else:
                # For job description upload
                if job_desc:
                    # Extract keywords from JD
                    jd_keywords = extract_keywords_simple(job_desc, top_n=25)
                    
                    # Find matches
                    resume_lower = resume_text.lower()
                    found = [kw for kw in jd_keywords if kw.lower() in resume_lower]
                    keyword_score = (len(found) / len(jd_keywords)) * 100 if jd_keywords else 0
                    
                    # Semantic similarity
                    semantic_score = simple_text_similarity(resume_text, job_desc)
                    combined_score = (keyword_score * 0.7) + (semantic_score * 0.3)
                    
                    col1, col2, col3 = st.columns(3)
                    col1.metric("Combined Score", f"{combined_score:.1f}%")
                    col2.metric("Keyword Match", f"{keyword_score:.1f}%")
                    col3.metric("Semantic Match", f"{semantic_score:.1f}%")
                    
                    st.progress(int(combined_score))
                    
                    missing = list(set(jd_keywords) - set(found))
                    
                    st.subheader("❌ Missing Keywords from Job Description")
                    if missing:
                        for kw in missing[:15]:
                            st.markdown(f"- {kw}")
                    else:
                        st.success("All key terms found!")
                    
                    # Semantic insight
                    if semantic_score > 50:
                        st.success("✅ Your resume content aligns well with the job description!")
                    elif semantic_score > 30:
                        st.info("ℹ️ Moderate alignment. Consider using more terminology from the JD.")
                    else:
                        st.warning("⚠️ Low alignment. Rewrite sections to match the job's language.")
        
        except Exception as e:
            st.error(f"Error: {str(e)}")
    
    # Tips
    st.markdown("---")
    st.subheader("💡 Tips for Better Results")
    st.markdown("""
    - ✅ Use exact keywords from job descriptions
    - ✅ Quantify achievements (e.g., 'increased by 20%')
    - ✅ Include a dedicated **Skills** section
    - ✅ Tailor your resume for each application
    """)

elif st.button("Analyze") and not uploaded_file:
    st.warning("Please upload a resume first.")