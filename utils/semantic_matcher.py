# utils/semantic_matcher.py

import spacy
import numpy as np
import re
from sklearn.metrics.pairwise import cosine_similarity

# Load model (will be available from app.py)
try:
    nlp = spacy.load("en_core_web_sm")
except:
    import subprocess
    import sys
    subprocess.check_call([sys.executable, "-m", "spacy", "download", "en_core_web_sm"])
    nlp = spacy.load("en_core_web_sm")

def get_doc_embedding(text):
    if not text.strip():
        return np.zeros((96,))
    doc = nlp(text.lower())
    vectors = [token.vector for token in doc if token.has_vector and not token.is_stop]
    if not vectors:
        return np.zeros((96,))
    return np.mean(vectors, axis=0)

def semantic_match_score(resume_text, job_description_text):
    if not resume_text.strip() or not job_description_text.strip():
        return 0.0
    resume_vec = get_doc_embedding(resume_text).reshape(1, -1)
    job_vec = get_doc_embedding(job_description_text).reshape(1, -1)
    similarity = cosine_similarity(resume_vec, job_vec)[0][0]
    return similarity * 100

def extract_keywords_from_jd(job_description, top_n=20):
    from sklearn.feature_extraction.text import CountVectorizer
    text = re.sub(r'[^a-zA-Z\s]', '', job_description.lower())
    vectorizer = CountVectorizer(stop_words='english', ngram_range=(1, 2), max_features=top_n)
    X = vectorizer.fit_transform([text])
    feature_names = vectorizer.get_feature_names_out()
    freq = X.toarray()[0]
    keyword_freq = list(zip(feature_names, freq))
    keyword_freq.sort(key=lambda x: x[1], reverse=True)
    return [kw for kw, _ in keyword_freq[:top_n]]