# Job Application Assistant

Local-first assistant for managing job application workflows with document ingestion, chat context, and structured persistence.

## Structured Extraction
- Deterministic structured extraction for job descriptions, profile/resume text, projects, and experience source documents.
- Strict Pydantic output validation with repository-level JSON schemas in `schemas/`.
- Evidence metadata attached to extracted facts for literal source traceability.
- No-fabrication policy: missing values return `null` or `[]`, never invented facts.
- Parser tests do not require live Ollama; deterministic fixtures are used for repeatability.

## Fit Scoring
- Deterministic weighted fit scoring across six dimensions with strict threshold bands.
- Project relevance ranking with stable deterministic ordering.
- Gap analysis and recommendation decision support derived only from structured evidence.
- Low-fit hard blocking rule below score `60` for both resume and cover-letter generation.
- Fit analysis persistence in database tables (`fit_reports`, `selected_projects`).

### Fit Analysis API
- `POST /api/chats/{chat_id}/fit-analysis`
- `GET /api/chats/{chat_id}/fit-analysis`
- `GET /api/chats/{chat_id}/fit-analysis/{fit_report_id}`

## Resume Generation
- Deterministic resume generation using structured JD/profile/projects/experience plus fit report input.
- Strict low-fit gating: score `< 60` or `resume_generation_allowed=false` blocks generation and persistence.
- Exactly 4 selected projects, each with exactly 2 bullets.
- Experience bullet rules: `Research Assistant` has 3 bullets; all other roles have 2 bullets.
- Canonical skills categories are always present and source-supported.
- ATS coverage report is computed for source-supported required/preferred keywords.
- Source-grounded validation includes deferred renderer checks for compile and one-page fit.

### Resume API
- `POST /api/resume/generate`
- `POST /api/chats/{chat_id}/resume/generate`
- `GET /api/chats/{chat_id}/resume/latest`
- `POST /api/resume/validate`
- `GET /api/chats/{chat_id}/resume/ats`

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

## Fit Scoring Test Commands
```powershell
cd "C:\Users\rohit\Documents\Personal Projects\Job Application Assistant\backend"
.\.venv\Scripts\python.exe -m pytest tests\unit\test_fit_scorer.py
.\.venv\Scripts\python.exe -m pytest tests\unit\test_gap_analyzer.py
.\.venv\Scripts\python.exe -m pytest tests\unit\test_fit_analysis_service.py
.\.venv\Scripts\python.exe -m pytest tests\integration\test_fit_analysis_api.py
.\.venv\Scripts\python.exe -m pytest tests\regression
```

## Resume Test Commands
```powershell
cd "C:\Users\rohit\Documents\Personal Projects\Job Application Assistant\backend"
.\.venv\Scripts\python.exe -m pytest tests\regression
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m pytest --cov=app
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m compileall app
```

## Not Yet Implemented
- cover letter generation
- LaTeX rendering
- PDF generation
- desktop UI
- email strategy
- dashboard features

## Documentation
- Structured extraction workflow and endpoint usage: `docs/structured_extraction.md`
- Fit scoring workflow and endpoint usage: `docs/fit_scoring.md`
- Resume generation workflow and endpoint usage: `docs/resume_generation.md`
- Backend environment setup: `docs/backend_setup.md`
- Regression notes: `docs/regression_log.md`
