from app.services.dashboard.regression_log_parser import (
    parse_regression_log,
    parse_regression_log_text,
)

SAMPLE = """- Mistake:
\tSomething broke during a refactor.
- Root cause:
\tA dependency was wired incorrectly.
- Fix:
\tRewired the dependency and added a test.
- Regression:
\tAdded a regression test for the wiring.
- Lesson:
\tWire dependencies through the framework.
- Prevention:
\tReview signatures after refactors.

- Mistake:
\tAn incomplete entry.
- Fix:
\tPartial fix only.
"""


def test_parses_complete_entry() -> None:
    summary = parse_regression_log_text(SAMPLE)
    assert summary.total_entries == 2
    assert summary.complete_entries == 1
    complete = next(entry for entry in summary.entries if entry.is_complete)
    assert complete.mistake
    assert complete.root_cause
    assert complete.fix
    assert complete.regression
    assert complete.lesson
    assert complete.prevention


def test_incomplete_entry_flagged() -> None:
    summary = parse_regression_log_text(SAMPLE)
    incomplete = [entry for entry in summary.entries if not entry.is_complete]
    assert incomplete
    assert incomplete[0].mistake == "An incomplete entry."


def test_empty_log_returns_warning() -> None:
    summary = parse_regression_log_text("")
    assert summary.total_entries == 0
    assert summary.warnings


def test_repository_regression_log_has_complete_entry() -> None:
    summary = parse_regression_log()
    assert summary.total_entries >= 1
    assert summary.complete_entries >= 1
