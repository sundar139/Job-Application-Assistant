# Job Application Assistant

Local-first assistant for managing job application workflows with document ingestion, chat context, and structured persistence.

## Structured Extraction
- Deterministic structured extraction for job descriptions, profile/resume text, projects, and experience source documents.
- Strict Pydantic output validation with repository-level JSON schemas in `schemas/`.
- Evidence metadata attached to extracted facts for literal source traceability.
- No-fabrication policy: missing values return `null` or `[]`, never invented facts.
- Parser tests do not require live Ollama; deterministic fixtures are used for repeatability.

## Repository Layout
- `backend/`: FastAPI backend, SQLite models, services, and tests.
- `data/eval/fixtures/`: deterministic synthetic fixture corpus.
- `docs/`: setup and regression documentation.

## Backend Quick Start (Windows PowerShell)
```powershell
cd "C:\Users\rohit\Documents\Personal Projects\Job Application Assistant\backend"
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip setuptools wheel
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

## Structured Extraction Test Commands
```powershell
cd "C:\Users\rohit\Documents\Personal Projects\Job Application Assistant\backend"
.\.venv\Scripts\python.exe -m pytest tests\unit\test_jd_parser.py
.\.venv\Scripts\python.exe -m pytest tests\unit\test_profile_parser.py
.\.venv\Scripts\python.exe -m pytest tests\unit\test_projects_parser.py
.\.venv\Scripts\python.exe -m pytest tests\unit\test_experience_parser.py
.\.venv\Scripts\python.exe -m pytest tests\integration\test_structured_extraction_api.py
```

## Documentation
- Structured extraction workflow and endpoint usage: `docs/structured_extraction.md`
- Backend environment setup: `docs/backend_setup.md`
- Regression notes: `docs/regression_log.md`
