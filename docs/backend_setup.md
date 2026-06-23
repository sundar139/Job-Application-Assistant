# Backend Setup (Windows PowerShell)

```powershell
cd "C:\Users\rohit\Documents\Personal Projects\Job Application Assistant\backend"
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip setuptools wheel
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Optional manual Ollama test:

```powershell
curl.exe -X POST "http://localhost:11434/api/generate" -H "Content-Type: application/json" -d "{\"model\":\"qwen3:8b\",\"prompt\":\"hello\",\"stream\":false}"
```
