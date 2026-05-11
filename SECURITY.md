# Security Risk Mitigations

## 1. Prompt Injection Mitigation

Uploaded resumes and job descriptions are treated as untrusted input. The project mitigates prompt injection risks via:
- Input sanitization and basic keyword detection.
- Structured prompting instructing the LLM to ignore out-of-context commands.
- JSON-only structured output requirements.
- Strict Pydantic schema validation before any downstream use. LLM outputs are rejected if they deviate from the expected structure.

## 2. Data Privacy / PII Protection

Resume parsing is performed locally for PDF and DOCX files without external text extraction services. 
- Logs are strictly masked and avoid plaintext sensitive data such as emails, phone numbers, addresses, full resume content, or API keys.
- Safe logging patterns are used to record error types and workflow failures without dumping raw candidate documents to standard output or log files.

## 3. API Key Protection

Gemini credentials and other secrets are protected by:
- Loading from environment variables using `python-dotenv`.
- Keeping API keys strictly in the `.env` file, outside of the codebase.
- Utilizing a `.gitignore` file that explicitly excludes `.env` and related secret files so credentials are never committed to version control.
- Ensuring the code never hardcodes API keys or prints them during error handling or debugging.

## 4. Hallucination Mitigation

To prevent the LLM from fabricating candidate experience or requirements:
- The system mandates JSON-only responses and strict Pydantic validation for JD extraction, candidate extraction, and scoring.
- Prompts instruct the model to use empty lists or strings for missing information, rather than hallucinating it.
- Scoring is strictly evidence-based, anchoring the LLM's evaluation to the extracted candidate data and the JD requirements.
- The human-in-the-loop (HR override) support provides an essential final review mechanism to catch any automated evaluation discrepancies.

## 5. Unauthorized Access Mitigation

The application prepares for secure deployment environments:
- The backend relies on a purely local, sequential logic flow preventing outside modification.
- API requests are made directly server-to-server.

## 6. Safe Upload Validation

To prevent malicious file uploads or unauthorized execution:
- The ingestion layer rigorously validates file extensions (`.pdf`, `.docx`, `.txt`) and file sizes before any parsing occurs.
- Unsupported or overly large files are immediately rejected.
- Uploaded files are strictly processed as static documents and never executed.
- The application follows a validation-first workflow, ensuring inputs are deemed safe before touching the core pipeline.

## 7. Safe Error Handling

The project ensures robust and secure operations by:
- Following a strict validation-first workflow where inputs are checked prior to parsing or LLM invocation.
- Using comprehensive exception handling during parsing and embedding operations to prevent application crashes.
- Utilizing parameterized SQLite queries (`?` placeholders) for database operations to prevent SQL injection during override storage.
- Ensuring errors are logged safely, completely omitting API keys, full resume texts, or JD content from error stack traces.
