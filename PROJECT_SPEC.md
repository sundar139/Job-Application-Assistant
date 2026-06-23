# Project Specification

## Architecture
- FastAPI backend in `backend/app`.
- SQLite persistence with SQLAlchemy 2.x models.
- Local storage for uploaded documents.
- Text extraction for PDF, DOCX, Markdown, and TXT.
- Ollama client wrapper with task-to-model routing.
- Structured extraction parsers for job descriptions, profile/resume text, projects, and experience documents.
- Evidence-traced extraction outputs persisted in `structured_extractions`.
- Deterministic fit scoring engine with weighted dimensions and project relevance ranking.
- Gap analysis and recommendation engine for fit decision support.
- Deterministic resume generation with source-grounded validation and chat-scoped persistence.

## Current Backend Capabilities
- Health endpoint with environment and database connectivity status.
- Chat and message CRUD APIs.
- Chat-scoped document upload with metadata persistence and text extraction.
- Deterministic test fixtures and automated unit/integration coverage.
- Extraction endpoints:
	- `POST /api/extraction/jd`
	- `POST /api/extraction/profile`
	- `POST /api/extraction/projects`
	- `POST /api/extraction/experience`
	- `POST /api/chats/{chat_id}/extraction/run`
- Root-level JSON schemas exported to `schemas/`.
- Strict no-fabrication extraction policy with literal evidence metadata.
- Fit scoring and analysis:
	- `POST /api/chats/{chat_id}/fit-analysis`
	- `GET /api/chats/{chat_id}/fit-analysis`
	- `GET /api/chats/{chat_id}/fit-analysis/{fit_report_id}`
	- deterministic score banding and recommendation thresholds
	- strict low-fit generation blocking below score `60`
	- persisted reports (`fit_reports`) and selected projects (`selected_projects`)
- Resume generation and validation:
	- `POST /api/resume/generate`
	- `POST /api/chats/{chat_id}/resume/generate`
	- `GET /api/chats/{chat_id}/resume/latest`
	- `POST /api/resume/validate`
	- `GET /api/chats/{chat_id}/resume/ats`
	- deterministic project selection with exactly 4 projects
	- deterministic bullet rules (projects=2 each, Research Assistant=3, other roles=2)
	- canonical skills categories and ATS coverage report generation
	- source-grounded claim checks with deferred renderer-dependent checks
	- persisted resume content in `resume_contents`

## Planned Expansion
- Additional generation and validation workflows will be layered on top of the current schema and services.
- Live-model-assisted extraction remains optional and is not required for deterministic test execution.

## Explicitly Out Of Scope In Current Implementation
- cover letter generation
- LaTeX rendering
- PDF generation
- desktop UI
- email strategy
- dashboard features
