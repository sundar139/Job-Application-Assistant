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
