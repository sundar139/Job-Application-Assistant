# Structured Extraction

## Scope
The backend supports deterministic structured extraction for:
- Job descriptions
- Resume/profile text
- Projects source documents
- Experience source documents

Outputs are validated against strict Pydantic contracts and exported JSON schemas in the repository-level `schemas/` directory.

## No-Fabrication Rule
Extraction is source-grounded:
- Extractors only use provided input text.
- Missing scalar fields are returned as `null`.
- Missing list fields are returned as `[]`.
- The system does not invent company names, job titles, employers, dates, certifications, links, metrics, tools, or locations.

## Evidence Tracing Rule
Each extraction output includes evidence metadata for extracted facts.
Evidence fields include:
- `field_name`
- `extracted_value`
- `evidence_text`
- `character_start`
- `character_end`

`evidence_text` is a literal excerpt from the source text.

## Deterministic Fixtures
Tests use synthetic deterministic fixtures in `data/eval/fixtures/` to ensure:
- Stable parser behavior
- Repeatable CI runs
- No dependency on external model servers

Expected deterministic outputs are stored in:
- `data/eval/fixtures/expected/`

## Optional LLM Path
The project keeps an Ollama client for future assisted extraction flows.
Current parser tests are deterministic and do not require a live Ollama server.

## Run Parser and API Tests
From `backend/`:

```powershell
.\.venv\Scripts\python.exe -m pytest tests\unit\test_jd_parser.py
.\.venv\Scripts\python.exe -m pytest tests\unit\test_profile_parser.py
.\.venv\Scripts\python.exe -m pytest tests\unit\test_projects_parser.py
.\.venv\Scripts\python.exe -m pytest tests\unit\test_experience_parser.py
.\.venv\Scripts\python.exe -m pytest tests\integration\test_structured_extraction_api.py
```

## Local API Usage
Start the API from `backend/`:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Example direct extraction with raw text:

```powershell
curl.exe -X POST "http://127.0.0.1:8000/api/extraction/jd" -H "Content-Type: application/json" -d "{\"text\":\"Company: Pond & Company\\nRole: AI Engineer\\nLocation: Georgia\"}"
```

Example extraction using an uploaded document id:

```powershell
curl.exe -X POST "http://127.0.0.1:8000/api/extraction/profile" -H "Content-Type: application/json" -d "{\"document_id\":\"<document-id>\"}"
```

Example combined extraction run:

```powershell
curl.exe -X POST "http://127.0.0.1:8000/api/chats/<chat-id>/extraction/run" -H "Content-Type: application/json" -d "{\"job_description_document_id\":\"<jd-doc-id>\",\"resume_document_id\":\"<resume-doc-id>\",\"projects_document_id\":\"<projects-doc-id>\",\"experience_document_id\":\"<experience-doc-id>\"}"
```
