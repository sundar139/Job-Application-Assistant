- Mistake:
	Introduced an invalid health endpoint dependency expression during a refactor.
- Root cause:
	Mixed direct generator consumption with FastAPI dependency injection.
- Fix:
	Replaced the expression with `Depends(get_db)` and mounted the health router directly.
- Regression:
	Added a stabilization pass for route dependency wiring and test fixture setup.
- Lesson:
	Route dependencies should always use FastAPI's dependency system for request-scoped resources.
- Prevention:
	Keep route handlers free of manual generator/session construction and verify endpoint signatures after refactors.

- Mistake:
	The backend virtual environment could not run tests because `pytest` was unavailable.
- Root cause:
	The environment was missing a complete editable install with development dependencies.
- Fix:
	Repaired the existing `.venv` and installed the backend package with dev extras using `python -m pip install -e ".[dev]"`.
- Regression:
	Validated by running tests through the venv interpreter with `\.venv\Scripts\python.exe -m pytest`.
- Lesson:
	A created virtual environment is not sufficient until the project and dev extras are installed.
- Prevention:
	Document exact Windows setup commands, including editable dev installation and venv-scoped test execution.

- Mistake:
	Unsupported metric detection initially did not flag fabricated percentages in resume bullets.
- Root cause:
	The regex used a trailing word boundary after `%`, which prevented matches when `%` was followed by whitespace.
- Fix:
	Updated metric token extraction to `\d+(?:\.\d+)?%` and validated through resume regression tests.
- Regression:
	Added regression assertion that a fabricated `99%` metric fails validation with an unsupported-metric warning.
- Lesson:
	Metric parsing should rely on simple, boundary-safe patterns and be validated against realistic sentence punctuation.
- Prevention:
	Add targeted regex coverage for percentage extraction in validation-focused regression tests before merging.

- Mistake:
	Committed desktop generated artifacts and dependency directories in the initial desktop scaffold commit.
- Root cause:
	Used broad staging (`git add apps/desktop`) before updating ignore rules for frontend build and dependency outputs.
- Fix:
	Added desktop ignore entries, removed tracked generated files from git, and committed a cleanup patch that preserves source files only.
- Regression:
	Validated the tracked file list for `apps/desktop` excludes `node_modules`, `dist`, `dist-electron`, and `.env`.
- Lesson:
	Frontend workspaces must have ignore rules in place before first broad staging.
- Prevention:
	Use path-targeted staging for source/config files and verify `git diff --cached --name-only` before commit.

- Mistake:
	`npm run lint` failed for the desktop workspace because ESLint 9 could not find a configuration file.
- Root cause:
	The scaffold shipped a legacy `.eslintrc.cjs`, but ESLint 9 requires flat configuration (`eslint.config.js`).
- Fix:
	Replaced the legacy config with a flat `eslint.config.js` wiring `@typescript-eslint`, `react-hooks`, and `react-refresh`, disabled the core `no-undef` rule for TypeScript (handled by the compiler), and removed an unused import surfaced once linting ran.
- Regression:
	Verified `npm run lint` exits zero and `npm run typecheck`, `npm run test`, and `npm run build` still pass.
- Lesson:
	A lint script that never executed can hide latent issues; verify the tool actually runs, not just that the script exists.
- Prevention:
	Run `npm run lint` as part of every desktop subtask verification, not only typecheck/test/build.

- Mistake:
	Résumé LaTeX sections were emitted with doubled backslashes (`\\textbf`, `\\begin{itemize}`, `\\item`, `\\end{itemize}`) and literal `\n` sequences, so a real compile failed with `! LaTeX Error: There's no line here to end.`
- Root cause:
	`_resume_sections` over-escaped LaTeX control sequences (writing `"\\\\textbf"` for a single `\textbf`) and joined entries with a literal `"\\n"` instead of a newline. The header rendered correctly from the template, and the only check that exercised the section bodies was the real PDF compile test, which was skipped on machines without a LaTeX compiler — so the defect was never caught.
- Fix:
	Rewrote `_resume_sections` to emit single-backslash commands and real newlines, and structured each entry so no section begins or ends with an orphan `\\` line break.
- Regression:
	Added `tests/regression/test_latex_command_escaping.py`, a compiler-independent guard asserting the rendered résumé `.tex` contains single-backslash commands and none of the doubled `\\textbf`/`\\begin`/`\\item`/`\\end`/`\n` sequences. The real compile test (`tests/integration/test_pdf_compilation.py`) now passes with both résumé and cover letter compiling to exactly one page.
- Lesson:
	A test that only asserts an artifact path exists proves nothing about the artifact's correctness; the meaningful check (compilation) was gated behind an optional tool and silently skipped.
- Prevention:
	Keep a compiler-independent assertion on generated LaTeX structure so escaping defects fail in CI without requiring a compiler, and treat skipped integration tests as coverage gaps to backstop, not as passing.

- Mistake:
	A fresh checkout running `uvicorn app.main:app` crashed on startup with `sqlite3.OperationalError: unable to open database file`.
- Root cause:
	The default database URL is `sqlite:///./data/app.db`, but nothing created the `data/` directory and SQLite will not create a missing parent. The test suite masked it: the `db_session` fixture pre-creates the directory and sets `SKIP_STARTUP_DB_INIT=1`, so startup `init_db()` never ran against a missing directory.
- Fix:
	`init_db()` now creates the SQLite parent directory and the configured storage directory before `create_all`.
- Regression:
	Added `tests/regression/test_init_db_creates_data_dir.py`, which points the database at a non-existent nested directory and asserts `init_db()` creates it without raising.
- Lesson:
	Passing tests do not prove the app starts; fixtures that prepare the environment can hide real startup failures that a user would hit immediately.
- Prevention:
	Smoke-test the real startup path (launch the server) in addition to the test suite, and have startup create the runtime directories it depends on.

- Mistake:
	The real desktop workflow (run extraction, then run fit analysis) returned a 500 from `/chats/{id}/fit-analysis` with `ValidationError: ... for MatchedItem`.
- Root cause:
	`_experience_dimension` built `MatchedItem(item=role.title, evidence=role.evidence)`, passing `ExperienceRoleExtraction.evidence` (a list of `EvidenceItem`) where `MatchedItem.evidence` expects a list of `MatchEvidence`. This only succeeds when the evidence list is empty. The backend fit tests used curated fixtures whose experience evidence was empty, and the desktop E2E suite uses a mocked backend, so neither layer exercised real extraction output — even though the renderer posts the extraction result straight to fit analysis.
- Fix:
	Added `_match_evidence_from_items` to convert `EvidenceItem` into `MatchEvidence` (mapping `evidence_text` to `source_value`, `extracted_value` to `matched_value`, and carrying the source identifiers), and used it when constructing the experience dimension's matched items.
- Regression:
	Added `tests/integration/test_extraction_to_fit_workflow.py`, which uploads the sample documents, runs extraction, and posts the extraction output to fit analysis (the exact contract the renderer uses), asserting a 200 and converted match evidence.
- Lesson:
	Curated fixtures that differ in shape from real pipeline output can hide contract mismatches between stages; mocked E2E plus fixture-based unit tests left the actual extraction-to-fit boundary untested.
- Prevention:
	Cover stage-to-stage data contracts with at least one test that feeds real upstream output downstream, and run the live workflow against the server during smoke testing.

- Mistake:
	The `artifactPanel` E2E test "blocks saving invalid JSON" failed intermittently with `strict mode violation: getByRole('alert') resolved to 2 elements`, depending on whether a real backend was running.
- Root cause:
	`useBackendStatus` polls `/health`, and `installBackendMock` only intercepted `/api/*`, so the health poll made a real cross-origin call to the configured backend URL. Its success/timing varied with whether a backend was actually listening, intermittently rendering the `AppShell` offline banner (a second `role="alert"`).
- Fix:
	`installBackendMock` now also intercepts `/health` and returns a healthy response, keeping the backend-status banner deterministic and the E2E suite hermetic.
- Regression:
	Re-ran the E2E suite repeatedly with the real backend both running and stopped; the previously intermittent test now passes deterministically (25/25).
- Lesson:
	An E2E suite labelled "mocked backend" is only hermetic if every endpoint the renderer calls is intercepted; an unmocked `/health` leaked real environment state into the tests.
- Prevention:
	Intercept all renderer-initiated endpoints (including health/status polls) in the E2E mock so results never depend on whether a real backend is running.
