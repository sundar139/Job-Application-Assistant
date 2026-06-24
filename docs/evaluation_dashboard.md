# Evaluation Dashboard

The evaluation dashboard demonstrates the measurable reliability of the local-first
application system. It reports quality metrics, claim risks, evidence traces, application
history, and a parsed view of the regression log. Everything is computed from persisted
local records and validation outputs — there is no external telemetry and no data leaves
the machine.

## Local-only rule

Metrics are local project reliability metrics, not external product telemetry. Nothing is
sent to any third party. The dashboard reads from the local SQLite database
(`evaluation_metrics`, `claim_risks`, `evidence_traces`, persisted résumés, fit reports,
chats) and the repository regression log. Dashboard numbers always match the database
query results.

## Metrics logging stages

Metrics are logged for these pipeline stages:

- `document_upload`
- `structured_extraction`
- `fit_analysis`
- `resume_generation`
- `cover_letter_generation`
- `latex_rendering`
- `strategy_generation`
- `networking_generation`
- `user_json_edit`
- `validation_run`
- `full_application_package`

Logging is defensive: if a metric write fails, the main pipeline continues and a warning is
returned. Metric payloads store counts, scores, IDs, and compact summaries — never full
private résumé text. User edits store only the edited field path and artifact type.

Each metric row records: `id`, `chat_id`, `application_id`, `stage`, `metric_name`,
`metric_value`, `metric_unit`, `status`, `duration_ms`, `warning_count`,
`unsupported_claim_count`, `validation_error_count`, `payload_json`, and `created_at`.

## The 15 quality metrics

See `docs/quality_metrics.md` for definitions. When a metric does not have enough data, it
is returned as unavailable with a clear warning and the UI shows “Not enough data” — never
a fake zero.

## Claim risk detector

The claim risk detector classifies generated text (résumé bullets, cover letter paragraphs,
emails, strategy text, user-edited JSON) against the supporting source evidence:

- **low** — directly supported by evidence.
- **medium** — partially supported or worded more broadly than evidence (includes a
  recommended fix).
- **high** — contains an unsupported metric, date, figure, GitHub link, or proper noun
  (employer, title, certification, tool, project, company, etc.) and includes a recommended
  fix.

No validation warning is hidden: every elevated-risk claim surfaces a warning.

## Evidence trace behavior

Evidence traces link generated text to compact source excerpts. Every generated résumé
bullet exposes at least one evidence source when the source data supports it; each trace
carries the source filename, source section, and a truncated excerpt (full source documents
are never exposed). A generated bullet with no supporting evidence carries a visible
warning. The JSON editor can request traces by field path.

## Dashboard filters

The dashboard supports filtering by date range, company, job title, score band, status,
and metric stage. Filters are applied to the database queries, and the displayed numbers
reflect the filtered rows.

## Backend API endpoints

- `POST /api/metrics` — log one metric record.
- `GET /api/chats/{chat_id}/metrics` — list metrics for a chat.
- `GET /api/metrics/summary` — aggregated metric summaries (filterable).
- `GET /api/dashboard/summary` — full `DashboardSnapshot`.
- `GET /api/dashboard/quality` — the 15 quality metrics.
- `GET /api/dashboard/claim-risks` — claim risks (filter by risk level).
- `GET /api/chats/{chat_id}/claim-risks` — claim risks for a chat.
- `GET /api/chats/{chat_id}/evidence-traces` — evidence traces for a chat.
- `GET /api/artifacts/{artifact_id}/evidence-traces` — evidence traces for a résumé artifact.
- `GET /api/dashboard/regression-log` — parsed regression log entries.

Empty database returns null metrics with warnings, not fake zeros. Invalid chat IDs return a
clean 404. No endpoint sends data outside the local app.

## Desktop dashboard workflow

Open a chat and select the **Dashboard** tab in the artifact panel. The workspace shows:

- a metric grid with all 15 metrics (unavailable metrics show “Not enough data”),
- compile statistics (résumé/cover letter compile success, one-page success, LaTeX error
  frequency),
- ATS keyword coverage,
- fit score analytics (score distribution and band counts),
- application history (chat/application counts, statuses, score bands, generated artifacts),
- an unsupported-claim risk panel (claim text, risk level, reason, recommended fix),
- an evidence trace panel (source filename, section, excerpt),
- logged metric summaries,
- and a regression log panel (mistake / root cause / fix / regression / lesson / prevention).

Filters at the top update the store and the API request parameters. Backend errors are shown
cleanly. The résumé and cover letter JSON editors expose collapsible evidence trace access
and a “Revalidate claims & evidence” action, and the Validation tab shows claim risks with
risk level and recommended fix. High-risk claims are visually distinct.

## Regression log quality requirement

The regression log (`docs/regression_log.md`) uses the structured format
`- Mistake:` / `- Root cause:` / `- Fix:` / `- Regression:` / `- Lesson:` / `- Prevention:`.
The parser counts an entry as complete only when all six fields are present. A regression
test asserts the repository log contains at least one complete entry.

## Backend test commands

```powershell
cd "C:\Users\rohit\Documents\Personal Projects\Job Application Assistant\backend"
.\.venv\Scripts\python.exe -m pytest tests\unit\test_metrics_contracts.py tests\unit\test_metrics_logger.py tests\unit\test_metrics_aggregator.py
.\.venv\Scripts\python.exe -m pytest tests\unit\test_claim_risk_detector.py tests\unit\test_evidence_trace_service.py tests\unit\test_dashboard_service.py
.\.venv\Scripts\python.exe -m pytest tests\integration\test_metrics_api.py tests\integration\test_dashboard_api.py
.\.venv\Scripts\python.exe -m pytest tests\regression
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m pytest --cov=app
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m compileall app
```

## Desktop test commands

```powershell
cd "C:\Users\rohit\Documents\Personal Projects\Job Application Assistant\apps\desktop"
npm run typecheck
npm run lint
npm run test
npm run test:e2e
npm run build
```

## Known environment caveats

- The real PDF compile test is skipped when no `tectonic`/`pdflatex` compiler is installed.
- The full Electron-launch end-to-end suite runs renderer-only against a mocked backend.

## Not complete yet

Cloud deployment, packaging installers, external telemetry, and hosted analytics are not
part of this implementation. The dashboard is local-first only.
