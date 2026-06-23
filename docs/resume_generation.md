# Resume Generation Workflow

## Scope
Resume generation currently produces a validated `resume_content.json` structure from deterministic structured inputs.

Supported in this repository:
- low-fit gating and deterministic generation
- project selection, bullet optimization, skills optimization, and ATS scoring
- source-grounded validation checks and chat-scoped persistence/retrieval APIs

Not complete in this repository:
- cover letter generation
- LaTeX rendering
- PDF generation
- desktop UI
- email strategy
- dashboard features

## Low-Fit Gate
Resume generation is blocked when either condition is true:
- fit score is below `60`
- `resume_generation_allowed` is `false`

When blocked:
- response sets `blocked=true`
- `resume_content` is `null`
- no resume content record is persisted

## Resume JSON Structure
Top-level `ResumeContent` fields:
- `header`
- `experience`
- `projects`
- `skills`
- `education`
- `ats_report`
- `validation_result`
- `source_trace`
- optional linkage metadata: `fit_report_id`, `chat_id`, `generated_at`

## Project Selection Behavior
- Exactly 4 projects are always selected for allowed generation.
- Selection prefers `fit_report.top_project_candidates` when all 4 resolve to source projects.
- Fallback uses ranked `fit_report.project_relevance_scores` and takes the top 4 resolvable projects.
- GitHub links are copied from source project extraction entries.

## Bullet Rules
- Each selected project has exactly 2 bullets.
- `Research Assistant` experience has exactly 3 bullets.
- Every other experience role has exactly 2 bullets.
- Bullets are optimized deterministically from source text and source metrics.

## Skills Optimizer Categories
The skills section always includes these canonical categories:
- Agentic AI & LLM Orchestration
- ML & Deep Learning
- Cloud & Deployment
- Data Engineering & Databases
- MLOps & Observability
- Programming & Tools

Skills are source-supported only and ordered deterministically, front-loading supported required JD skills/tools.

## ATS Coverage Calculation
- Required coverage is computed over source-supported required JD keywords (`required_skills + required_tools`).
- Preferred coverage is computed over source-supported preferred JD keywords (`preferred_skills + preferred_tools`).
- Unsupported required JD keywords are tracked separately and excluded from supported-required denominator.
- Warnings are emitted when source-supported required keywords are missing or coverage drops below 80%.

## Source-Grounded Claim Validation
Validation checks enforce source support for:
- employers
- titles
- dates
- tools and skills
- certifications and GitHub links
- placeholders and pre-render escaping checks

Renderer-dependent checks are present but deferred until rendering workflows are enabled.

## Validation Checklist
Current validator checks:
- `exactly_4_projects`
- `each_project_has_2_bullets`
- `research_assistant_has_3_bullets`
- `other_roles_have_2_bullets`
- `no_unsupported_employers`
- `no_unsupported_titles`
- `no_unsupported_dates`
- `no_unsupported_tools`
- `no_fake_certifications`
- `no_fake_github_links`
- `no_missing_placeholders`
- `no_broken_latex_escaping_precheck`
- `resume_compile_success_deferred`
- `resume_one_page_deferred`

## API Endpoints
- `POST /api/resume/generate`
- `POST /api/chats/{chat_id}/resume/generate`
- `GET /api/chats/{chat_id}/resume/latest`
- `POST /api/resume/validate`
- `GET /api/chats/{chat_id}/resume/ats`

## Test Commands
Run from `backend`:

```powershell
.\.venv\Scripts\python.exe -m pytest tests\regression
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m pytest --cov=app
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m compileall app
```
