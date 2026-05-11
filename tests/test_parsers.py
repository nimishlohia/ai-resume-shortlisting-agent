from src.parsers.resume_parser import ResumeParser

parser = ResumeParser()

text = parser.parse("sample_resume.pdf")

print(text[:1000])