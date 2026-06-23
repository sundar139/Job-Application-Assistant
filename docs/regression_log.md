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
