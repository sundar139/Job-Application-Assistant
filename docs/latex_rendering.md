# LaTeX Rendering Workflow

## Overview
The rendering layer converts validated structured resume and cover letter content into `.tex` and (when a compiler exists) `.pdf` artifacts.

## Compiler Behavior
Supported compilers on Windows:
- `tectonic` (preferred when available)
- `pdflatex` (MiKTeX / TeX Live)

If no compiler is installed:
- `.tex` generation still succeeds
- compile result is returned with structured `missing_compiler` error
- no fake PDF is generated
- compiler-dependent integration tests are skipped with a clear reason

## Windows Install Notes
- MiKTeX: install MiKTeX and ensure `pdflatex` is on `PATH`
- Tectonic: install Tectonic and ensure `tectonic` is on `PATH`

## Page Counting
- Page counting uses PyMuPDF (`fitz`).
- If PDF exists, renderer records `page_count`.
- If PDF is missing/unreadable, renderer returns a structured error.

## Artifact Storage
Rendered artifacts are stored under:
- `data/generated/applications/{chat_id}/{artifact_id}/`

## API Endpoints
- `POST /api/cover-letter/generate`
- `POST /api/chats/{chat_id}/cover-letter/generate`
- `GET /api/chats/{chat_id}/cover-letter/latest`
- `POST /api/render/resume`
- `POST /api/render/cover-letter`
- `POST /api/chats/{chat_id}/render/application`
- `GET /api/chats/{chat_id}/artifacts`
- `GET /api/artifacts/{artifact_id}`

## Test Commands
Run from `backend`:

```powershell
.\.venv\Scripts\python.exe -m pytest tests\unit\test_latex_escape.py tests\unit\test_placeholder_injector.py
.\.venv\Scripts\python.exe -m pytest tests\unit\test_latex_compiler.py tests\unit\test_page_counter.py
.\.venv\Scripts\python.exe -m pytest tests\integration\test_rendering_api.py
.\.venv\Scripts\python.exe -m pytest tests\integration\test_pdf_compilation.py
.\.venv\Scripts\python.exe -m pytest tests\regression
.\.venv\Scripts\python.exe -m pytest --cov=app
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m compileall app
```

## Out Of Scope
Not complete in this repository:
- desktop UI
- email strategy
- networking workflow automation
- dashboard features
