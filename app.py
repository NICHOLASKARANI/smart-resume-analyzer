import streamlit as st
import re
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from utils.extractor import extract_text
from utils.keywords import ROLE_KEYWORDS

# Page config must be the first Streamlit command
st.set_page_config(page_title="Smart Resume Analyzer", layout="wide")

# Simple keyword extractor without spaCy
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

def simple_text_similarity(text1, text2):
    """Simple cosine similarity using word frequency"""
    vectorizer = CountVectorizer(stop_words='english', max_features=100)
    try:
        vectors = vectorizer.fit_transform([text1, text2])
        similarity = cosine_similarity(vectors[0:1], vectors[1:2])[0][0]
        return similarity * 100
    except:
        return 0

# Title and description
st.title("🎯 Smart Resume Analyzer")
st.markdown("Upload your resume and analyze against job requirements")
st.markdown("---")

# File uploader
uploaded_file = st.file_uploader(
    "📄 Upload Resume (PDF/DOCX/TXT)", 
    type=["pdf", "docx", "txt"],
    key="resume_uploader"
)

# Mode selection
mode = st.radio(
    "Mode:", 
    ["📋 Predefined Role", "📝 Job Description Upload"],
    key="mode_selector"
)

# Conditional inputs based on mode
if mode == "📋 Predefined Role":
    selected_role = st.selectbox(
        "Select Role", 
        list(ROLE_KEYWORDS.keys()),
        key="role_selector"
    )
    job_desc = None
else:
    job_desc = st.text_area(
        "📝 Paste Job Description", 
        height=200,
        key="jd_input"
    )
    selected_role = None

# Analyze button with unique key
analyze_clicked = st.button("🔍 Analyze Resume", type="primary", key="analyze_btn")

# Process analysis
if analyze_clicked:
    if not uploaded_file:
        st.warning("⚠️ Please upload a resume first.")
    elif mode == "📝 Job Description Upload" and not job_desc:
        st.warning("⚠️ Please paste a job description.")
    else:
        with st.spinner("🔄 Processing your resume..."):
            try:
                # Extract text from resume
                resume_text = extract_text(uploaded_file)
                
                if not resume_text.strip():
                    st.error("❌ Could not extract text from file. Please check the format.")
                else:
                    st.success("✅ Resume extracted successfully!")
                    
                    # Show resume preview
                    with st.expander("📄 Resume Preview (first 500 characters)"):
                        st.text(resume_text[:500])
                    
                    st.markdown("---")
                    
                    if mode == "📋 Predefined Role" and selected_role:
                        # Simple keyword matching for predefined roles
                        role_keywords = ROLE_KEYWORDS.get(selected_role, [])
                        resume_lower = resume_text.lower()
                        found = [kw for kw in role_keywords if kw.lower() in resume_lower]
                        score = (len(found) / len(role_keywords)) * 100 if role_keywords else 0
                        missing = list(set(role_keywords) - set(found))
                        
                        # Display metrics
                        col1, col2, col3 = st.columns(3)
                        col1.metric("🎯 Match Score", f"{score:.1f}%")
                        col2.metric("✅ Keywords Found", len(found))
                        col3.metric("❌ Missing Skills", len(missing))
                        
                        # Progress bar
                        st.progress(int(score))
                        
                        # Results columns
                        colA, colB = st.columns(2)
                        with colA:
                            st.subheader("✅ Keywords Found")
                            if found:
                                st.success(", ".join(found[:15]))
                                if len(found) > 15:
                                    st.caption(f"... and {len(found) - 15} more")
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
                    
                    elif mode == "📝 Job Description Upload" and job_desc:
                        # Extract keywords from JD
                        jd_keywords = extract_keywords_simple(job_desc, top_n=25)
                        
                        if jd_keywords:
                            # Find matches
                            resume_lower = resume_text.lower()
                            found = [kw for kw in jd_keywords if kw.lower() in resume_lower]
                            keyword_score = (len(found) / len(jd_keywords)) * 100
                            
                            # Semantic similarity
                            semantic_score = simple_text_similarity(resume_text, job_desc)
                            combined_score = (keyword_score * 0.7) + (semantic_score * 0.3)
                            missing = list(set(jd_keywords) - set(found))
                            
                            # Display metrics
                            col1, col2, col3, col4 = st.columns(4)
                            col1.metric("🎯 Combined Score", f"{combined_score:.1f}%")
                            col2.metric("📝 Keyword Match", f"{keyword_score:.1f}%")
                            col3.metric("🧠 Semantic Match", f"{semantic_score:.1f}%")
                            col4.metric("🔑 JD Keywords", len(jd_keywords))
                            
                            # Progress bar
                            st.progress(int(combined_score))
                            
                            # Tabs for detailed results
                            tab1, tab2, tab3 = st.tabs(["✅ Found Keywords", "❌ Missing Keywords", "📊 JD Keywords"])
                            
                            with tab1:
                                if found:
                                    st.success(", ".join(found[:15]))
                                else:
                                    st.warning("No keywords from JD found in your resume")
                            
                            with tab2:
                                if missing:
                                    st.error("These keywords are missing from your resume:")
                                    for kw in missing[:15]:
                                        st.markdown(f"- {kw}")
                                else:
                                    st.success("All key terms found! Great job!")
                            
                            with tab3:
                                st.info("Top keywords extracted from job description:")
                                st.code(", ".join(jd_keywords[:20]))
                            
                            # AI Semantic Insight
                            st.subheader("🧠 AI Semantic Insight")
                            if semantic_score > 50:
                                st.success("✅ Your resume content aligns well with the job description!")
                            elif semantic_score > 30:
                                st.info("ℹ️ Moderate alignment. Consider using more terminology from the JD.")
                            else:
                                st.warning("⚠️ Low alignment. Rewrite sections to match the job's language.")
                        else:
                            st.error("Could not extract keywords from job description. Please provide more text.")
                    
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

# Footer
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: gray;'>Made with ❤️ using Streamlit & scikit-learn</div>",
    unsafe_allow_html=True
)