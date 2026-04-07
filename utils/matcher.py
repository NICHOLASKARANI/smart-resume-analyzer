import re

def extract_keywords_from_resume(text, keywords):
    text = text.lower()
    found = []
    for kw in keywords:
        if re.search(r'\b' + re.escape(kw.lower()) + r'\b', text):
            found.append(kw)
    return found

def analyze_resume(text, role):
    from utils.keywords import ROLE_KEYWORDS
    keywords = ROLE_KEYWORDS.get(role, [])
    found = extract_keywords_from_resume(text, keywords)
    score = (len(found) / len(keywords)) * 100 if keywords else 0
    missing = list(set(keywords) - set(found))
    return score, found, missing

def analyze_with_job_description(resume_text, jd_text):
    from sklearn.feature_extraction.text import CountVectorizer
    import re
    
    # Extract keywords from JD
    clean_jd = re.sub(r'[^a-zA-Z\s]', '', jd_text.lower())
    vec = CountVectorizer(stop_words='english', max_features=20)
    X = vec.fit_transform([clean_jd])
    keywords = vec.get_feature_names_out()
    
    # Match with resume
    found = extract_keywords_from_resume(resume_text, keywords)
    keyword_score = (len(found) / len(keywords)) * 100 if keywords else 0
    
    # Simple semantic (word overlap)
    resume_words = set(re.findall(r'\b[a-z]{3,}\b', resume_text.lower()))
    jd_words = set(re.findall(r'\b[a-z]{3,}\b', jd_text.lower()))
    semantic_score = (len(resume_words & jd_words) / len(jd_words)) * 100 if jd_words else 0
    
    combined = (keyword_score * 0.7) + (semantic_score * 0.3)
    
    return {
        "combined_score": combined,
        "keyword_score": keyword_score,
        "semantic_score": semantic_score,
        "found_keywords": found,
        "missing_keywords": list(set(keywords) - set(found)),
        "all_jd_keywords": list(keywords)
    }