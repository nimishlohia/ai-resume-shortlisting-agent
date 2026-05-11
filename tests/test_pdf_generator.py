from src.reports.pdf_generator import PDFReportGenerator

candidates = [
    {
        "rank": 1,
        "candidate_name": "John Doe",
        "weighted_total": 8.5,
        "recommendation": "Hire",
        "skills_match": {
            "score": 9,
            "justification": "Strong technical alignment."
        },
        "experience_relevance": {
            "score": 8,
            "justification": "Relevant development experience."
        }
    },
    {
        "rank": 2,
        "candidate_name": "Alice Smith",
        "weighted_total": 7.1,
        "recommendation": "Consider"
    }
]

generator = PDFReportGenerator()

generator.generate_report(
    candidates,
    "outputs/shortlist_report.pdf"
)

print("PDF generated successfully.")