# utils/keywords.py

ROLE_KEYWORDS = {
    "Data Scientist": [
        "python", "sql", "machine learning", "statistics", "pandas", "numpy",
        "scikit-learn", "tensorflow", "pytorch", "data visualization", "tableau",
        "power bi", "a/b testing", "hadoop", "spark", "nlp", "deep learning"
    ],
    "Software Engineer": [
        "python", "java", "c++", "javascript", "data structures", "algorithms",
        "git", "docker", "kubernetes", "aws", "ci/cd", "rest api", "sql",
        "unit testing", "agile", "scrum", "react", "node.js", "spring boot"
    ],
    "Product Manager": [
        "agile", "scrum", "jira", "product roadmap", "user stories", "market research",
        "competitive analysis", "kpi", "metrics", "customer development", "prototyping",
        "figma", "b2b", "b2c", "stakeholder management", "prioritization"
    ],
    "Cybersecurity Analyst": [
        "network security", "firewall", "ids", "ips", "siem", "risk assessment",
        "vulnerability scanning", "penetration testing", "incident response",
        "compliance", "iso 27001", "nist", "encryption", "authentication", "linux"
    ]
}

def get_all_keywords():
    """Return all unique keywords across roles"""
    all_keys = set()
    for role, keywords in ROLE_KEYWORDS.items():
        all_keys.update(keywords)
    return list(all_keys)