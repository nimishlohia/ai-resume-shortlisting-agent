from src.agents.jd_agent import JDParserAgent

jd_text = """
We are hiring a Python AI Engineer.

Requirements:
- Python
- Machine Learning
- FastAPI
- 2+ years experience
- Bachelor's degree in Computer Science
- Experience with LLMs preferred
"""

agent = JDParserAgent()

result = agent.parse(jd_text)

print(result)