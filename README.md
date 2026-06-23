# Job Application Assistant

Local-first assistant for managing job application workflows with document ingestion, chat context, and structured persistence.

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
