# Project Specification

## Architecture
- FastAPI backend in `backend/app`.
- SQLite persistence with SQLAlchemy 2.x models.
- Local storage for uploaded documents.
- Text extraction for PDF, DOCX, Markdown, and TXT.
- Ollama client wrapper with task-to-model routing.

## Current Backend Capabilities
- Health endpoint with environment and database connectivity status.
- Chat and message CRUD APIs.
- Chat-scoped document upload with metadata persistence and text extraction.
- Deterministic test fixtures and automated unit/integration coverage.

## Planned Expansion
- Additional generation and validation workflows will be layered on top of the current schema and services.
