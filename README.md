# AI Resume Shortlisting Agent

## 1. Project Overview

The AI Resume Shortlisting Agent is an internship JD-aligned prototype for screening resumes against a job description. It parses the JD, extracts structured candidate profiles from resumes, compares candidates semantically, applies a fixed scoring rubric, ranks candidates, supports human override, and generates a shortlist PDF report.

## 2. End-to-End Workflow

1. JD Parsing
2. Resume Parsing
3. Semantic Matching
4. Scoring Rubric
5. Candidate Ranking
6. Human Override
7. PDF Report Generation
8. Security Mitigation

## 3. LLM Chosen

- **Model**: Gemini 2.5 Flash
- **Provider**: Google

Gemini 2.5 Flash was chosen for fast inference, cost efficiency, strong structured output generation, and suitability for AI agent workflows that require repeated JSON-based extraction and scoring.

## 4. Agent Framework

- **Framework**: CrewAI
CrewAI Version:1.14.4
The project is structured for a sequential multi-agent pipeline using `Process.sequential`. Each agent has a focused responsibility:

- JD Parser Agent extracts structured requirements from the job description.
- Resume Parser Agent extracts structured candidate fields from parsed resume text.
- Semantic Matching compares candidate and JD profiles using embeddings.
- Scoring Agent applies the mandatory scoring rubric.
- Ranking Agent sorts candidates by total score.
- Human Override records HR adjustments and reasons.
- PDF Report Generator creates the final shortlist report.

The final Streamlit app calls `run_pipeline(jd_text, resume_texts)` from `src/agents/crew_pipeline.py`, which orchestrates the existing backend modules without duplicating business logic.

## 5. Agent Flow Diagram

```text
JD Input
↓
JD Parser Agent
↓
Resume Parser Agent
↓
Semantic Matching
↓
Scoring Agent
↓
Ranking Agent
↓
Human Override
↓
PDF Report
```

## 6. Prompt Design

Prompts are designed for structured extraction and evaluation. Agents instruct Gemini to return JSON-only outputs, avoid markdown, avoid hallucinating missing fields, and use empty lists or empty strings when information is not present.

The scoring prompt is evidence-based: it uses the candidate profile as the source of candidate evidence, the JD profile as evaluation context, and semantic similarity scores as supporting context. Outputs are parsed as JSON and validated with Pydantic schemas before use.

## 7. Semantic Matching

Semantic matching uses `sentence-transformers` with the `all-MiniLM-L6-v2` model. Candidate profile fields are compared against JD fields using cosine similarity.

The matcher computes:
- skills similarity between candidate skills and JD required skills
- project similarity between candidate projects and JD responsibilities
- overall similarity between combined candidate and JD profiles

## 8. Human-in-the-loop Override

The project includes human override support so HR can adjust a candidate score and provide an override reason. Overrides are stored in SQLite with candidate name, original score, updated score, reason, and timestamp for auditability.

## 9. Security Mitigations

- Resume uploads are restricted to PDF and DOCX.
- Uploaded files are validated before parsing.
- Empty JD input is rejected.
- LLM outputs are parsed as JSON and validated with Pydantic schemas.
- Overrides are saved with parameterized SQLite operations.
- PDF reports are written only inside `outputs/`.

## 10. Setup Instructions

```bash
python -m venv .venv
pip install -r requirements.txt
copy .env.example .env
streamlit run app.py
```

Set your Gemini key in `.env`:
```env
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-2.5-flash
```

## 11. Streamlit Usage Instructions

```bash
streamlit run app.py
```

## 11. JD Upload Workflow

The application allows HR to upload the Job Description as a document rather than manually pasting it.
- **Supported Formats**: `.pdf`, `.docx`, `.txt`
- **Fallback**: A manual text entry box is provided in case the HR prefers pasting the JD.
- The file is securely validated, parsed locally, and its text is passed into the `JDParserAgent` to extract structured requirements.

## 12. Resume Upload Workflow

The core input step supports batch candidate upload.
- **Supported Formats**: `.pdf`, `.docx`
- HR can upload multiple resumes at once. The app displays success/failure status per file.
- Strict size and extension validation runs before any text extraction.

## 13. LinkedIn URL Support

To accommodate mixed candidate input, the app includes a lightweight, optional field for a LinkedIn URL.
- **Workflow**: HR can paste a candidate's LinkedIn URL alongside the uploaded resumes.
- **Handling**: The URL is captured and appended to the analysis pipeline for the AI to consider if relevant. No external web scraping or APIs are implemented, strictly keeping the workflow simple and fast.

## 14. Report Generation Workflow

The PDF shortlist report is generated with `reportlab` and saved by default in `outputs/`.
- HR can specify a **User-Defined Save Folder** directly in the UI (e.g., `C:/Reports`). The app will create the directory if it doesn't exist.
- The report includes:
  - Ranked candidates with names and weighted totals.
  - Hiring recommendations (Hire, Consider, No Hire).
  - Rubric score breakdowns with one-line justifications.
  - Override details (if a score was adjusted by HR).
- HR can also instantly download the PDF directly from the browser.

## 15. Tech Stack

- Streamlit
- CrewAI
- Gemini 2.5 Flash
- sentence-transformers
- PyMuPDF
- python-docx
- reportlab
- Pydantic
- SQLite
- python-dotenv
