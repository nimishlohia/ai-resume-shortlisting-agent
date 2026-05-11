from src.agents.resume_agent import ResumeProfileAgent

resume_text = """
John Doe

Python Developer

Skills:
Python, Machine Learning, FastAPI, SQL

Projects:
AI Resume Screener
Chatbot using Gemini API

Experience:
2 years Python Developer at ABC Tech

Education:
B.Tech Computer Science

Certifications:
AWS Cloud Practitioner
"""

agent = ResumeProfileAgent()

result = agent.parse(resume_text)

print(result)