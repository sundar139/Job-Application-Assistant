# Desktop App

The desktop app is a local-first Windows workspace (Electron + React + TypeScript +
Tailwind) that runs the existing backend workflow without leaving the app. It talks
to the FastAPI backend over HTTP; all model work happens in the backend, never in the
renderer.

## Prerequisites

- Node.js and npm. The app requires `node >= 20` and `npm >= 10` (enforced via the
  `engines` field). It was verified on **Node v24.16.0 / npm 11.13.0**, and also runs
  on the Node 20 and 22 LTS lines. If Node is missing, install with:
  ```powershell
  winget install OpenJS.NodeJS.LTS
  ```
  > Note: Node 24 exposed an Electron extraction issue in this environment (the
  > electron postinstall can silently fail to unpack the binary). The `doctor` and
  > `repair:electron` scripts below handle it — see **Troubleshooting** at the end.
- The backend running locally (see the root `README.md` and `docs/backend_setup.md`).

## Setup and commands (Windows PowerShell)

```powershell
cd "C:\Users\rohit\Documents\Personal Projects\Job Application Assistant\apps\desktop"
npm install
npm run doctor       # verify Node/npm + Electron install health (run this first)
npm run dev          # Vite + Electron desktop app
npm run build        # typecheck + production bundle
npm run test         # Vitest unit/component tests
npm run test:e2e     # Playwright end-to-end (renderer + mocked backend)
npm run lint         # ESLint
npm run typecheck    # TypeScript, no emit
```

`npm install` runs `npm run doctor --postinstall` automatically; it prints a clear
warning (but never fails the install) if the Electron binary did not unpack. Run
`npm run doctor` before `npm run dev` to gate on a healthy Electron install — it exits
non-zero when the binary is missing or unrunnable.

`npm run dev:web` starts the renderer in a browser only (no Electron), bound to
`127.0.0.1:5173`. It is used by the Playwright suite and is handy for quick UI work.

## Backend URL configuration

The renderer reads the backend base URL from `VITE_BACKEND_URL`. Configure it in
`apps/desktop/.env` (copied from `.env.example`):

```
VITE_BACKEND_URL=http://127.0.0.1:8000
```

If the variable is missing the API client raises a clear `missing_backend_url` error
instead of calling an undefined host.

## Running backend + desktop together

1. Start the backend:
   ```powershell
   cd "C:\Users\rohit\Documents\Personal Projects\Job Application Assistant\backend"
   .\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
   ```
2. Start the desktop app in a second terminal:
   ```powershell
   cd "C:\Users\rohit\Documents\Personal Projects\Job Application Assistant\apps\desktop"
   npm run dev
   ```

When the backend is not reachable, the app shows a clear "Backend offline" banner and
the rest of the UI remains usable.

## UI layout

A top title bar (with a Settings button) sits above a three-column workspace:

- **Left — Sidebar:** chat list, New Chat, and search.
- **Center — Workflow panel:** file upload, pipeline actions, fit summary, and the
  conversation thread/composer.
- **Right — Artifact panel:** tabbed fit report, résumé JSON, cover letter JSON,
  rendered documents, and validation warnings.

The Chat Info panel and Settings open as modals (Escape closes them).

## Sidebar behavior

- **New Chat** creates a backend chat and selects it.
- Chats display as `Company – Job Title`, or `Untitled Application` when those fields
  are not yet known.
- The list is sorted newest first.
- **Search** matches company, job title, date, fit score, status, notes, and keywords.
- **Right-click** a chat for a context menu: **Rename**, **Delete**, **Share**
  (copies a summary to the clipboard), and **Info** (opens the metadata panel).
- The **Info** panel shows company, job title, created date/time, fit score, status,
  generated files, notes, selected projects, and last edited time.

Rename uses `PATCH /api/chats/{id}`; delete uses the existing delete endpoint.

## File upload workflow

- Drag files onto the dropzone or click to browse. Choose a file type: job
  description, base résumé/profile, Projects.md, Experience.md, résumé/cover-letter
  LaTeX templates, or other.
- Supported types: `.pdf`, `.md`, `.txt`, `.docx`, `.tex`. Unsupported files show a
  validation message and are not uploaded.
- A pasted job description in the composer can be saved as a job-description document
  with "Use as job description".
- The uploaded-file list shows filename, kind, upload status, extraction status, and a
  text preview. The dropzone is disabled while an upload is in flight.

## Pipeline workflow

Each stage is run explicitly (nothing auto-runs) and shows a status of pending,
running, success, blocked, or failed:

1. **Run extraction** — needs a job description; on success the chat title updates to
   `Company – Job Title`.
2. **Run fit analysis** — needs extraction output.
3. **Generate résumé** / **Generate cover letter** — enabled only when the fit report
   allows generation.
4. **Render application documents**.

Low fit (score `< 60`) blocks résumé, cover letter, and rendering; the blocked stages
are disabled and explain why. Stage actions cannot be double-submitted, and a failure
stops only that stage — the rest of the app keeps working. Errors appear in an error
banner, never a browser alert.

## JSON editor behavior

The Résumé and Cover letter tabs show the generated content in a JSON editor that:

- supports field-level editing of the JSON document,
- validates JSON syntax as you type,
- shows an "Unsaved changes" marker (dirty state),
- blocks **Save** while the JSON is invalid,
- prompts before discarding unsaved edits when switching tabs.

## PDF preview behavior

The Documents tab embeds the most recent rendered résumé PDF when one is available
(streamed via `GET /api/artifacts/{id}/download`). When no PDF exists it shows a clean
explanation rather than crashing.

### When no PDF compiler is installed

Rendering still produces LaTeX source, but no PDF is generated without a LaTeX
compiler (tectonic or pdflatex). In that case the preview clearly states that a
compiler may not be installed and that the LaTeX source was still generated. The
backend's real PDF-compilation test is skipped on machines without a compiler.

## Settings behavior

Settings open from the title bar and persist to the backend (`GET/PUT /api/settings`,
plus `/api/memories`, `/api/notes`, `/api/references`), cached to `localStorage` as a
fallback so they survive restarts even when the backend is briefly unavailable. A
status line shows saving / saved / failed. Sections:

- **Saved Memories** — preferred résumé style, target roles, location preferences,
  work authorization wording, preferred project ordering, tone, default output mode,
  plus free-form memories.
- **Notes** — reusable or job-specific notes.
- **References** — base résumé, Projects.md, Experience.md, résumé/cover-letter LaTeX
  templates, portfolio links, GitHub links, publications.
- **Model Settings** — JD parser, fit scorer, résumé generator, cover letter
  generator, and embedding models (defaults come from backend configuration).
- **PDF Settings** — résumé/cover-letter templates, one-page enforcement, compile
  engine, font size mode, margin mode.

## Strategy workspace

The artifact panel includes a **Strategy** tab. After fit analysis, résumé, and cover
letter generation, open it and click **Generate strategy** to build the application
strategy package. The workspace has four sub-tabs:

- **Strategy** — application recommendation, positioning, strengths, risks, submission
  and follow-up plans, materials checklist, and timeline.
- **Emails** — the generated email templates with subject character counts, body word
  counts, bracketed placeholders, copy-to-clipboard, and inline validation warnings. For
  low-fit roles, apply-oriented emails are blocked and a notice is shown.
- **Interview prep** — screening, technical, behavioral, project deep-dive, company/role,
  and risk questions, plus questions to ask and a preparation checklist.
- **Networking** — manual LinkedIn search queries (copyable), outreach templates, a
  follow-up timeline, and the contact tracker (add, edit, update status, add notes, set a
  next follow-up, delete). The UI states clearly that this is manual search only; the app
  never scrapes or automates LinkedIn. Backend errors are shown cleanly in the workspace.

See `docs/application_strategy.md` and `docs/networking_rules.md` for the full rules.

## Evaluation dashboard

The artifact panel includes a **Dashboard** tab showing local reliability metrics computed
from persisted records (no external telemetry). It displays all 15 quality metrics
(unavailable metrics show “Not enough data” instead of zero), compile statistics, ATS
coverage, fit score analytics, application history, an unsupported-claim risk panel, an
evidence trace panel, logged metric summaries, and a parsed regression log. Filters for date
range, company, job title, score band, status, and metric stage update the API request.

The résumé and cover letter JSON editors expose collapsible evidence trace access and a
“Revalidate claims & evidence” action, and the Validation tab lists claim risks with risk
level and recommended fix. High-risk claims are visually distinct.

See `docs/evaluation_dashboard.md` and `docs/quality_metrics.md` for the full rules.

## Security model

The app follows secure Electron practices: `contextIsolation: true`,
`nodeIntegration: false`, a preload bridge only, no remote module, and no arbitrary
shell execution from the renderer. The PDF download endpoint refuses unknown artifact
ids and any path outside the data directory.

## Troubleshooting

### "Electron failed to install correctly, please delete node_modules/electron…"

This means the Electron binary did not unpack during `npm install`. On Node 24 the
electron postinstall can silently no-op (the bundled `extract-zip` fails to settle),
leaving `node_modules/electron/dist` without `electron.exe`, so `npm run dev` exits
with code 1.

Fix it without a full reinstall:

```powershell
cd "C:\Users\rohit\Documents\Personal Projects\Job Application Assistant\apps\desktop"
npm run repair:electron   # rebuilds, then extracts the cached download if needed
npm run doctor            # confirm: "OK: Electron is installed correctly and runnable."
```

`npm run repair:electron` only touches `node_modules` (never source, never committed):
it runs `npm rebuild electron`, and if the binary is still missing it extracts the
already-downloaded Electron zip from the local `@electron/get` cache.

If automatic repair cannot help (no cached download, or a non-Windows platform):

1. Delete `node_modules/electron`.
2. Delete `node_modules/.cache/electron` if present.
3. Run `npm install`.
4. If a fresh install on **Node 24** keeps producing a broken binary, install under a
   **Node 20 or 22 LTS** (where the extraction works), then run `npm run doctor`.

## Not complete yet

Cloud deployment, packaging installers, external telemetry, and hosted analytics are
intentionally **not** part of the desktop app.
