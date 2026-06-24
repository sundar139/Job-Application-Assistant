# Desktop UI — Implementation Plan

Builds the Windows desktop UI (Electron + React + TypeScript + Tailwind) on top of the
existing backend workflow. Each item is committed independently after its checks pass.

## Plan

- [x] Scaffold Electron + React + Tailwind workspace
- [x] Typed backend service layer
- [ ] Chat sidebar, search, and context actions
  - [x] Backend `PATCH /api/chats/{id}` for rename/notes/status
  - [x] `Sidebar` container + presentational `ChatList`
  - [x] App title bar restores smoke test
  - [x] Search by company/title/date/fit score/status/notes/keywords
  - [x] Info panel renders all required metadata fields
  - [x] Repaired `npm run lint` (ESLint 9 flat config)
- [x] Workflow chat area + file upload
  - [x] FileDropzone (kind select + type validation), UploadedFileList
  - [x] MessageThread + MessageComposer (paste JD → job-description upload)
  - [x] PipelineProgress with per-stage status and run buttons
  - [x] workflowStore + useWorkflow; low-fit blocks résumé/cover/render
  - [x] Errors render in ErrorBanner, not alerts
- [x] Settings panel with persistence
  - [x] Backend GET/PUT /api/settings + memories/notes/references CRUD (app_settings table)
  - [x] Five sections: Saved Memories, Notes, References, Model, PDF
  - [x] useSettings + settingsStore, backend primary with localStorage fallback
  - [x] Save status indicator; restart simulation preserves settings
- [x] Artifact panel, JSON editor, validation warnings, PDF preview
  - [x] ArtifactPanel (right column) with tabs: fit, résumé, cover letter, documents, validation
  - [x] JsonEditor with syntax validation, dirty state, save-blocked-on-invalid
  - [x] ValidationWarnings + PdfPreview (handles available + compiler-missing)
  - [x] Backend GET /api/artifacts/{id}/download (path-safe), useArtifacts + artifactStore
  - [x] Chat info panel moved into a modal opened by the Info action
- [x] Workflow orchestration state machine
  - [x] Pure derivePipeline() state machine; deterministic gating + prerequisite reasons
  - [x] MainPanel consumes the derived pipeline for disabled state and reasons
  - [x] Extraction syncs chat title to "Company – Job Title" via PATCH
  - [x] Info panel shows generated files + selected projects from stores
- [x] E2E + regression coverage
  - [x] Playwright specs (renderer + mocked backend, no Electron): sidebar, settingsPersistence, artifactPanel, desktopWorkflow
  - [x] Web-only dev:web server bound to 127.0.0.1 for stable headless runs
  - [x] 11 e2e passing incl. full mocked new-chat→preview workflow + low-fit block
- [x] Accessibility, polish, reliability pass
  - [x] Escape closes modal + context menu; focus-visible rings on buttons
  - [x] Backend offline banner via health polling (useBackendStatus)
  - [x] Double-submit prevention (ref guard); file upload disabled while uploading
  - [x] Settings save status; JSON editor unsaved-changes prompt on tab switch
- [x] Documentation
  - [x] docs/desktop_app.md, docs/user_guide.md
  - [x] README.md + PROJECT_SPEC.md updated (desktop section, corrected not-yet-implemented list)

## Verification commands

- Desktop: `npm run typecheck`, `npm run lint`, `npm run test`, `npm run build`, `npm run test:e2e`
- Backend: `.venv/Scripts/python.exe -m pytest`, `ruff check .`, `compileall app`

## Review

- Chat sidebar/context actions complete. Backend grew a single PATCH endpoint
  (no schema change). Desktop: 21 unit tests pass; lint repaired to ESLint 9 flat
  config. Backend: 189 passed, 1 skipped (no LaTeX compiler).
