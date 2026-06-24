import json
from datetime import UTC, datetime
from pathlib import Path

import pytest

from app.models.email import (
    EmailContent,
    EmailValidationCheck,
    EmailValidationResult,
    count_words,
)
from app.validators.strategy_validation import export_strategy_schemas

SELECTED_PROJECTS = [
    "Claims Triage Copilot",
    "Contract Intelligence Assistant",
    "Incident Narrative Analyzer",
    "Interview Prep Knowledge Graph",
]


def _body(word_count: int) -> str:
    # Build a deterministic body with an exact number of words.
    return " ".join(["alpha"] * word_count)


def _validation_result() -> EmailValidationResult:
    return EmailValidationResult(
        is_valid=True,
        checks=[
            EmailValidationCheck(
                check_id="seed",
                status="pass",
                risk_level="low",
                message="seed",
            )
        ],
    )


def _email(**overrides) -> EmailContent:
    body = overrides.pop("body", _body(150))
    defaults = dict(
        email_type="application_submission",
        subject="Application for AI Engineer at Pond & Company",
        greeting="Dear [Hiring Manager Name],",
        body=body,
        closing="Best regards, [Your Name]",
        placeholders=["[Hiring Manager Name]", "[Your Name]"],
        company_name="Pond & Company",
        job_title="AI Engineer",
        selected_project_names=list(SELECTED_PROJECTS),
        evidence_sources=[],
        validation_result=_validation_result(),
        word_count=count_words(body),
        generated_at=datetime.now(UTC),
    )
    defaults.update(overrides)
    return EmailContent(**defaults)


def test_valid_email_passes() -> None:
    email = _email()
    assert email.email_type == "application_submission"
    assert email.word_count == 150


def test_subject_over_limit_fails() -> None:
    with pytest.raises(ValueError):
        _email(subject="A" * 51)


def test_body_below_minimum_fails() -> None:
    with pytest.raises(ValueError):
        _email(body=_body(99))


def test_body_above_maximum_fails() -> None:
    with pytest.raises(ValueError):
        _email(body=_body(301))


def test_missing_greeting_fails() -> None:
    with pytest.raises(ValueError):
        _email(greeting="   ")


def test_missing_closing_fails() -> None:
    with pytest.raises(ValueError):
        _email(closing="   ")


def test_non_bracket_placeholder_fails() -> None:
    with pytest.raises(ValueError):
        _email(placeholders=["Hiring Manager Name"])


def test_word_count_mismatch_fails() -> None:
    with pytest.raises(ValueError):
        _email(body=_body(150), word_count=120)


def test_invalid_email_type_fails() -> None:
    with pytest.raises(ValueError):
        _email(email_type="cold_call")


def test_schema_files_are_valid_json() -> None:
    export_map = export_strategy_schemas()
    expected = {
        "email_output.schema.json",
        "application_strategy.schema.json",
        "interview_prep.schema.json",
        "networking_strategy.schema.json",
        "contact_tracker.schema.json",
        "strategy_package.schema.json",
    }
    assert expected.issubset(set(export_map.keys()))
    for path in export_map.values():
        assert isinstance(path, Path)
        loaded = json.loads(path.read_text(encoding="utf-8"))
        assert isinstance(loaded, dict)
