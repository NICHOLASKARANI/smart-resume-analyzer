# utils/keywords.py

ROLE_KEYWORDS = {
    "Data Scientist": [
        "python", "sql", "machine learning", "statistics", "pandas", "numpy",
        "scikit-learn", "tensorflow", "pytorch", "data visualization", "tableau",
        "power bi", "a/b testing", "hadoop", "spark", "nlp", "deep learning",
        "data mining", "big data", "etl", "data warehouse", "r language"
    ],
    "Software Engineer": [
        "python", "java", "c++", "javascript", "data structures", "algorithms",
        "git", "docker", "kubernetes", "aws", "ci/cd", "rest api", "sql",
        "unit testing", "agile", "scrum", "react", "node.js", "spring boot",
        "microservices", "mongodb", "postgresql", "linux", "devops"
    ],
    "Product Manager": [
        "agile", "scrum", "jira", "product roadmap", "user stories", "market research",
        "competitive analysis", "kpi", "metrics", "customer development", "prototyping",
        "figma", "b2b", "b2c", "stakeholder management", "prioritization",
        "product lifecycle", "user experience", "analytics", "a/b testing"
    ],
    "Cybersecurity Analyst": [
        "network security", "firewall", "ids", "ips", "siem", "risk assessment",
        "vulnerability scanning", "penetration testing", "incident response",
        "compliance", "iso 27001", "nist", "encryption", "authentication", "linux",
        "security audit", "threat analysis", "malware analysis", "cloud security"
    ],
    "DevOps Engineer": [
        "docker", "kubernetes", "jenkins", "gitlab ci", "aws", "azure", "gcp",
        "terraform", "ansible", "linux", "bash", "python", "ci/cd", "monitoring",
        "prometheus", "grafana", "nginx", "load balancing", "microservices"
    ],
    "Frontend Developer": [
        "react", "angular", "vue.js", "javascript", "typescript", "html5", "css3",
        "sass", "responsive design", "webpack", "redux", "rest api", "git",
        "ui/ux", "cross-browser", "performance optimization", "jest", "figma"
    ],
    "Backend Developer": [
        "python", "java", "node.js", "spring boot", "django", "flask", "rest api",
        "graphql", "microservices", "sql", "mongodb", "postgresql", "redis",
        "docker", "aws", "linux", "git", "oauth", "jwt", "celery"
    ]
}

def get_all_keywords():
    """Return all unique keywords across roles"""
    all_keys = set()
    for role, keywords in ROLE_KEYWORDS.items():
        all_keys.update(keywords)
    return list(all_keys)