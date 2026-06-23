# Project Specification

## Architecture
- FastAPI backend in `backend/app`.
- SQLite persistence with SQLAlchemy 2.x models.
- Local storage for uploaded documents.
- Text extraction for PDF, DOCX, Markdown, and TXT.
- Ollama client wrapper with task-to-model routing.
- Structured extraction parsers for job descriptions, profile/resume text, projects, and experience documents.
- Evidence-traced extraction outputs persisted in `structured_extractions`.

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

## Planned Expansion
- Additional generation and validation workflows will be layered on top of the current schema and services.
- Live-model-assisted extraction remains optional and is not required for deterministic test execution.
