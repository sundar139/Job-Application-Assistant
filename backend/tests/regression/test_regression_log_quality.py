"""Regression: the regression log contains at least one fully documented entry."""

from app.services.dashboard.regression_log_parser import parse_regression_log


def test_regression_log_has_a_complete_entry() -> None:
    summary = parse_regression_log()
    assert summary.total_entries >= 1
    assert summary.complete_entries >= 1

    complete = next(entry for entry in summary.entries if entry.is_complete)
    assert complete.mistake
    assert complete.root_cause
    assert complete.fix
    assert complete.regression
    assert complete.lesson
    assert complete.prevention
