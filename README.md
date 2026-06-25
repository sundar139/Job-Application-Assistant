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
- `apps/desktop/`: Electron + React + TypeScript desktop workspace.
- `data/eval/fixtures/`: deterministic synthetic fixture corpus.
- `docs/`: setup and regression documentation.

## Desktop App
A local-first Windows desktop app (Electron + React + TypeScript + Tailwind) runs the
full backend workflow without leaving the app: chat sidebar with search and context
actions, file upload, the extraction → fit → résumé → cover letter → render pipeline
with low-fit blocking, a JSON artifact editor with validation, a PDF preview, and
persistent settings. All model work runs through the backend.

Requires `node >= 20` and `npm >= 10` (enforced via `engines`). Verified on
**Node v24.16.0 / npm 11.13.0**; the Node 20 and 22 LTS lines also work.

```powershell
cd "C:\Users\rohit\Documents\Personal Projects\Job Application Assistant\apps\desktop"
npm install
npm run doctor       # verify Node/npm + Electron install health (run before dev)
npm run dev          # Vite + Electron desktop app
npm run build
npm run test
npm run test:e2e
```

The renderer reads the backend URL from `VITE_BACKEND_URL` (set in
`apps/desktop/.env`, default `http://127.0.0.1:8000`). See `docs/desktop_app.md` and
`docs/user_guide.md` for full details, including behavior when no LaTeX compiler is
installed.

If `npm run dev` reports *"Electron failed to install correctly"*, run
`npm run repair:electron` then `npm run doctor`. Node 24 exposed an Electron
extraction issue in this environment; the repair script fixes it from the local
download cache (node_modules only), or install under a Node 20/22 LTS. See the
Troubleshooting section in `docs/desktop_app.md`.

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

## Application Strategy and Networking
- Source-grounded application strategy package: positioning, submission plan, follow-up
  plan, materials checklist, timeline, and warnings, gated by fit score band.
- Eight grounded email types with strict validation (subject ≤ 50 chars, body 100–300
  words, bracketed placeholders, greeting and closing required, selected-project and
  company/title consistency, no unsupported claims).
- Interview preparation grounded in job responsibilities, selected projects, experience,
  and fit gaps.
- Manual LinkedIn search query generation only — no scraping, automation, bots, crawlers,
  or HTTP requests to linkedin.com.
- Networking strategy, outreach templates, follow-up timeline, and a local contact tracker.
- Low-fit roles never produce apply-oriented recommendations or submission emails.

## Evaluation Dashboard
- Local-first evaluation dashboard computed only from persisted records and validation
  outputs — no external telemetry.
- 15 quality metrics with honest "Not enough data" handling instead of fake zeros.
- Defensive pipeline metrics logging across all major stages (logging never breaks the
  pipeline).
- Claim risk detector (low/medium/high) for generated text, with recommended fixes.
- Evidence traces linking generated bullets to compact source excerpts (filename + section),
  surfaced in the dashboard and the résumé/cover letter JSON editors.
- Regression log parser and dashboard panel.

## Not Yet Implemented
- cloud deployment
- packaging installers
- external telemetry / hosted analytics

## Documentation
- Evaluation dashboard workflow: `docs/evaluation_dashboard.md`
- Quality metric definitions: `docs/quality_metrics.md`
- Application strategy workflow: `docs/application_strategy.md`
- Networking rules and contact tracking: `docs/networking_rules.md`
- Desktop app setup and workflow: `docs/desktop_app.md`
- End-to-end user guide: `docs/user_guide.md`
- Structured extraction workflow and endpoint usage: `docs/structured_extraction.md`
- Fit scoring workflow and endpoint usage: `docs/fit_scoring.md`
- Resume generation workflow and endpoint usage: `docs/resume_generation.md`
- LaTeX rendering workflow: `docs/latex_rendering.md`
- Backend environment setup: `docs/backend_setup.md`
- Regression notes: `docs/regression_log.md`
