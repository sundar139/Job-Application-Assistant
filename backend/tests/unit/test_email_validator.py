import json
from pathlib import Path

import pytest

from app.models.email import EmailContent
from app.models.fit import FitReport
from app.models.jd import JDExtraction
from app.models.resume import ResumeContent
from app.models.strategy import StrategyGenerationRequest
from app.services.strategy.email_generator import generate_emails
from app.services.strategy.email_validator import validate_email_against_sources

STRATEGY_FIXTURES = (
    Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures" / "strategy"
)


def _load(name: str) -> dict:
    return json.loads((STRATEGY_FIXTURES / name).read_text(encoding="utf-8"))


def _bundle(name: str = "sample_strategy_sources.json"):
    payload = _load(name)
    return (
        JDExtraction.model_validate(payload["job_description"]),
        ResumeContent.model_validate(payload["resume_content"]),
        FitReport.model_validate(payload["fit_report"]),
    )


def _first_email(name: str = "sample_strategy_sources.json") -> EmailContent:
    request = StrategyGenerationRequest.model_validate({"chat_id": None, **_load(name)})
    return generate_emails(request).emails[0]


def test_valid_email_passes_validator() -> None:
    jd, resume, fit = _bundle()
    email = _first_email()
    result = validate_email_against_sources(
        email, job_description=jd, resume_content=resume, fit_report=fit
    )
    assert result.is_valid is True


def test_wrong_project_fails() -> None:
    jd, resume, fit = _bundle()
    payload = _load("sample_email_with_wrong_project.json")
    email = EmailContent.model_validate(payload)
    result = validate_email_against_sources(
        email, job_description=jd, resume_content=resume, fit_report=fit
    )
    check = next(c for c in result.checks if c.check_id == "no_non_selected_project")
    assert check.status == "fail"
    assert result.is_valid is False


def test_company_mismatch_fails() -> None:
    jd, resume, fit = _bundle()
    email = _first_email().model_copy(update={"company_name": "Other Company"})
    result = validate_email_against_sources(
        email, job_description=jd, resume_content=resume, fit_report=fit
    )
    check = next(c for c in result.checks if c.check_id == "company_matches_source")
    assert check.status == "fail"


def test_job_title_mismatch_fails() -> None:
    jd, resume, fit = _bundle()
    email = _first_email().model_copy(update={"job_title": "Platform Engineer"})
    result = validate_email_against_sources(
        email, job_description=jd, resume_content=resume, fit_report=fit
    )
    check = next(c for c in result.checks if c.check_id == "job_title_matches_source")
    assert check.status == "fail"


def test_unsupported_claim_fails() -> None:
    jd, resume, fit = _bundle()
    payload = _load("sample_email_with_unsupported_claim.json")
    email = EmailContent.model_validate(payload)
    result = validate_email_against_sources(
        email, job_description=jd, resume_content=resume, fit_report=fit
    )
    check = next(c for c in result.checks if c.check_id == "no_unsupported_claims")
    assert check.status == "fail"


def test_low_fit_apply_oriented_email_fails_validator() -> None:
    jd, resume, _ = _bundle()
    _, _, low_fit = _bundle("sample_low_fit_strategy_sources.json")
    # Construct an apply-oriented email and validate it against a low-fit report.
    email = _first_email()  # application_submission
    assert email.email_type == "application_submission"
    result = validate_email_against_sources(
        email, job_description=jd, resume_content=resume, fit_report=low_fit
    )
    check = next(c for c in result.checks if c.check_id == "low_fit_no_apply_email")
    assert check.status == "fail"


def test_overlong_subject_rejected_by_model() -> None:
    payload = _load("sample_email_with_overlong_subject.json")
    with pytest.raises(ValueError):
        EmailContent.model_validate(payload)


def test_short_body_rejected_by_model() -> None:
    payload = _load("sample_email_with_short_body.json")
    with pytest.raises(ValueError):
        EmailContent.model_validate(payload)
