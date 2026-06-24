# User Guide

This guide walks through completing a job application end to end in the desktop app.
For setup and commands, see `docs/desktop_app.md`.

## 1. Start the app

1. Start the backend (`uvicorn app.main:app --reload`).
2. Start the desktop app (`npm run dev` in `apps/desktop`).

If you see a "Backend offline" banner, start the backend and it will clear
automatically.

## 2. Create an application

- Click **New Chat** in the sidebar. A new `Untitled Application` appears and is
  selected.

## 3. Add the job description and supporting files

- In the center panel, choose a file type and drop or browse for files:
  - the **job description**,
  - your **base résumé / profile**,
  - **Projects.md** and **Experience.md**,
  - optional LaTeX templates.
- You can also paste the job description into the composer and click **Use as job
  description**.
- Uploaded files appear in the list with their upload and extraction status.

## 4. Run extraction

- Click **Run extraction**. When it succeeds, the chat title updates to
  `Company – Job Title` and the sidebar entry updates too.

## 5. Run fit analysis

- Click **Run fit analysis**. The fit summary shows the score and band.
- **If the score is below 60:** the fit report, gaps, and action plan are shown, and
  résumé/cover letter/render actions are blocked. Use the Fit report tab in the
  artifact panel to review what to improve.
- **If the score is 60 or above:** generation actions become available.

## 6. Generate and edit content

- Click **Generate résumé** and **Generate cover letter**.
- Open the **Résumé** or **Cover letter** tab in the artifact panel to review the JSON.
- Edit fields directly. The editor marks unsaved changes, validates JSON syntax, and
  blocks saving invalid JSON. Click **Save** to keep your edits; you are prompted
  before leaving with unsaved changes.

## 7. Render and preview

- Click **Render application documents**.
- Open the **Documents** tab to preview the rendered PDF.
- If no LaTeX compiler (tectonic or pdflatex) is installed, the preview explains that
  the PDF is unavailable while the LaTeX source was still generated.

## 8. Review and manage

- The **Validation** tab lists any validation warnings (check id, status, risk level,
  message, and recommended fix).
- Right-click a chat to **Rename**, **Delete**, **Share** (copy a summary), or open
  **Info** (company, title, dates, fit score, status, generated files, notes, selected
  projects, last edited time).
- Use **Settings** for saved memories, notes, references, model selection, and PDF
  options. Settings persist across restarts.

## Not complete yet

Email strategy, LinkedIn/manual networking tools, contact tracking, and the analytics
dashboard are not implemented yet.
