from src.embeddings.semantic_matcher import SemanticMatcher

matcher = SemanticMatcher()

candidate_profile = {
    "skills": [
        "Python",
        "Machine Learning",
        "FastAPI"
    ],
    "projects": [
        "AI Resume Screener",
        "LLM Chatbot"
    ]
}

jd_profile = {
    "required_skills": [
        "Python",
        "Machine Learning",
        "FastAPI"
    ],
    "responsibilities": [
        "Build AI systems",
        "Develop backend APIs"
    ]
}

result = matcher.match_candidate_to_jd(
    candidate_profile,
    jd_profile
)

print(result)