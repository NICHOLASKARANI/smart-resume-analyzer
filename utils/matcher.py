# utils/matcher.py

import re
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity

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

def extract_keywords_from_resume(text, keyword_list):
    text = text.lower()
    found = []
    for kw in keyword_list:
        if re.search(r'\b' + re.escape(kw.lower()) + r'\b', text):
            found.append(kw)
    return found

def analyze_resume(resume_text, selected_role):
    from utils.keywords import ROLE_KEYWORDS
    role_keywords = ROLE_KEYWORDS.get(selected_role, [])
    if not role_keywords:
        return None, None, None
    
    resume_lower = resume_text.lower()
    found = [kw for kw in role_keywords if kw.lower() in resume_lower]
    score = (len(found) / len(role_keywords)) * 100
    missing = list(set(role_keywords) - set(found))
    return score, found, missing

def analyze_with_job_description(resume_text, job_description_text):
    # Extract keywords from JD
    jd_keywords = extract_keywords_simple(job_description_text, top_n=25)
    
    if not jd_keywords:
        return {
            "combined_score": 0,
            "keyword_score": 0,
            "semantic_score": 0,
            "found_keywords": [],
            "missing_keywords": [],
            "all_jd_keywords": []
        }
    
    # Find matches
    resume_lower = resume_text.lower()
    found = [kw for kw in jd_keywords if kw.lower() in resume_lower]
    keyword_score = (len(found) / len(jd_keywords)) * 100
    
    # Semantic similarity
    semantic_score = simple_text_similarity(resume_text, job_description_text)
    combined_score = (keyword_score * 0.7) + (semantic_score * 0.3)
    missing = list(set(jd_keywords) - set(found))
    
    return {
        "combined_score": combined_score,
        "keyword_score": keyword_score,
        "semantic_score": semantic_score,
        "found_keywords": found,
        "missing_keywords": missing,
        "all_jd_keywords": jd_keywords
    }