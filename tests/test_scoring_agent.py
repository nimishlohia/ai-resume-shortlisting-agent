from src.agents.scoring_agent import ScoringAgent

jd_profile = {
    "required_skills": [
        "Python",
        "Machine Learning",
        "FastAPI"
    ],
    "education_requirements": [
        "B.Tech Computer Science"
    ]
}

candidate_profile = {
    "candidate_name": "John Doe",
    "skills": [
        "Python",
        "Machine Learning",
        "FastAPI",
        "SQL"
    ],
    "projects": [
        "AI Resume Screener",
        "LLM Chatbot"
    ],
    "experience": [
        "2 years Python Developer"
    ],
    "education": [
        "B.Tech Computer Science"
    ],
    "certifications": [
        "AWS Cloud Practitioner"
    ]
}

semantic_scores = {
    "skills_similarity": 0.95,
    "project_similarity": 0.72,
    "overall_similarity": 0.83
}

agent = ScoringAgent()

result = agent.score_candidate(
    jd_profile,
    candidate_profile,
    semantic_scores
)

print(result)