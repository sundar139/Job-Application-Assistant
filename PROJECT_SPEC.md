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

- Desktop support endpoints:
	- `PATCH /api/chats/{chat_id}` for rename/notes/status updates
	- `GET/PUT /api/settings` with model defaults sourced from configuration
	- `GET/POST/DELETE /api/memories`, `/api/notes`, `/api/references`
	- `GET /api/artifacts/{artifact_id}/download` (path-safe PDF streaming)

## Desktop Application
- Electron + React + TypeScript + Tailwind workspace under `apps/desktop`.
- Secure Electron configuration: context isolation on, node integration off, preload
  bridge only, no remote module, no shell execution from the renderer.
- Typed API client with file upload, JSON requests, AbortController support, and
  explicit handling for missing URL, network, 4xx, and 5xx errors.
- Chat sidebar (search, context actions, info panel), workflow panel (upload +
  pipeline), artifact panel (JSON editor, validation, PDF preview), and persistent
  settings.
- Client-side pipeline state machine with deterministic gating and low-fit blocking.
- Vitest/RTL unit coverage and Playwright end-to-end coverage against a mocked backend.

## Planned Expansion
- Additional generation and validation workflows will be layered on top of the current schema and services.
- Live-model-assisted extraction remains optional and is not required for deterministic test execution.

## Application Strategy and Networking
- Source-grounded strategy package gated by fit score band: application strategy,
  interview preparation, grounded emails, and networking strategy.
- Eight email types with deterministic generation and strict validation (subject ≤ 50
  chars, body 100–300 words, bracketed placeholders, greeting and closing, selected-project
  and company/title consistency, no unsupported claims).
- Low-fit roles produce only gap-closing and learning-oriented guidance; apply-oriented
  emails and recommendations are blocked.
- Manual LinkedIn search guidance only: no scraping, automation, bots, crawlers, or HTTP
  requests to linkedin.com. Enforced by static-scan and renderer regression tests.
- Local contact tracker with status lifecycle, notes, follow-up dates, and contact events.
- Strategy/networking REST endpoints and a desktop Strategy workspace.
- See `docs/application_strategy.md` and `docs/networking_rules.md`.

## Evaluation Dashboard
- Local-first reliability metrics computed from persisted records and validation outputs;
  no external telemetry and no third-party analytics.
- 15 quality metrics with deterministic aggregation and database-faithful values;
  insufficient data returns null with a warning, never a fake zero.
- Defensive pipeline metrics logging (logging failures never break the pipeline) across
  extraction, fit analysis, résumé, cover letter, rendering, and strategy stages.
- Claim risk detector (low/medium/high) with recommended fixes, and evidence trace
  aggregation linking generated text to compact source excerpts.
- Metrics and dashboard REST endpoints, a desktop evaluation dashboard workspace, and
  evidence/claim views in the JSON editor and validation panel.
- See `docs/evaluation_dashboard.md` and `docs/quality_metrics.md`.

## Explicitly Out Of Scope In Current Implementation
- cloud deployment
- packaging installers
- external telemetry / hosted analytics
