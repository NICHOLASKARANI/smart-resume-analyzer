# utils/matcher.py

import re

def preprocess_text(text):
    """Basic cleaning & lowercasing"""
    text = text.lower()
    text = re.sub(r'[^a-z\s]', '', text)
    return text

def extract_keywords_from_resume(text, keyword_list):
    """Find which keywords from the list appear in resume text"""
    processed_text = preprocess_text(text)
    found = []
    
    for kw in keyword_list:
        # Match whole word or phrase
        pattern = r'\b' + re.escape(kw.lower()) + r'\b'
        if re.search(pattern, processed_text):
            found.append(kw)
    
    return found

def calculate_match_score(resume_text, role_keywords):
    """Calculate match score based on keyword presence"""
    found = extract_keywords_from_resume(resume_text, role_keywords)
    score = len(found) / len(role_keywords) if role_keywords else 0
    return score * 100, found

def get_missing_skills(role_keywords, found_keywords):
    """Return list of missing skills"""
    return list(set(role_keywords) - set(found_keywords))

def analyze_resume(resume_text, selected_role):
    """Analyze resume against predefined role"""
    from utils.keywords import ROLE_KEYWORDS
    
    role_keywords = ROLE_KEYWORDS.get(selected_role, [])
    if not role_keywords:
        return None, None, None
    
    score, found = calculate_match_score(resume_text, role_keywords)
    missing = get_missing_skills(role_keywords, found)
    return score, found, missing

def analyze_with_job_description(resume_text, job_description_text):
    """Analyze resume against custom job description"""
    from utils.semantic_matcher import extract_keywords_from_jd, semantic_match_score
    
    # Extract dynamic keywords from job description
    jd_keywords = extract_keywords_from_jd(job_description_text, top_n=25)
    
    if not jd_keywords:
        return {
            "combined_score": 0,
            "keyword_score": 0,
            "semantic_score": 0,
            "found_keywords": [],
            "missing_keywords": [],
            "all_jd_keywords": []
        }
    
    # Keyword matching
    found_keywords = extract_keywords_from_resume(resume_text, jd_keywords)
    keyword_score = (len(found_keywords) / len(jd_keywords)) * 100 if jd_keywords else 0
    
    # Semantic similarity
    semantic_score = semantic_match_score(resume_text, job_description_text)
    
    # Combined score (70% keyword, 30% semantic)
    combined_score = (keyword_score * 0.7) + (semantic_score * 0.3)
    
    missing_keywords = list(set(jd_keywords) - set(found_keywords))
    
    return {
        "combined_score": combined_score,
        "keyword_score": keyword_score,
        "semantic_score": semantic_score,
        "found_keywords": found_keywords,
        "missing_keywords": missing_keywords,
        "all_jd_keywords": jd_keywords
    }