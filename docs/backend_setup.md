# Backend Setup (Windows PowerShell)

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

Optional manual Ollama test:

```powershell
curl.exe -X POST "http://localhost:11434/api/generate" -H "Content-Type: application/json" -d "{\"model\":\"qwen3:8b\",\"prompt\":\"hello\",\"stream\":false}"
```
