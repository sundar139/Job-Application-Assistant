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
