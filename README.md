# Job Application Assistant

Local-first assistant for managing job application workflows with document ingestion, chat context, and structured persistence.

## Repository Layout
- `backend/`: FastAPI backend, SQLite models, services, and tests.
- `data/eval/fixtures/`: deterministic synthetic fixture corpus.
- `docs/`: setup and regression documentation.

## Backend Quick Start (Windows PowerShell)
```powershell
cd "C:\Users\rohit\OneDrive\Documents\Personal Projects\Job Application Assistant\backend"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[dev]"
pytest
ruff check .
uvicorn app.main:app --reload
```
