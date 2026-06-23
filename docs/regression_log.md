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
