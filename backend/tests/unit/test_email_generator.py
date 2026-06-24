import json
from pathlib import Path

from app.models.email import EMAIL_TYPES, count_words
from app.models.strategy import StrategyGenerationRequest
from app.services.strategy.email_generator import generate_emails

STRATEGY_FIXTURES = (
    Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures" / "strategy"
)
RESUME_PROJECTS = {
    "claims triage copilot",
    "contract intelligence assistant",
    "incident narrative analyzer",
    "interview prep knowledge graph",
}


def _load(name: str) -> dict:
    return json.loads((STRATEGY_FIXTURES / name).read_text(encoding="utf-8"))


def _request(name: str) -> StrategyGenerationRequest:
    return StrategyGenerationRequest.model_validate({"chat_id": None, **_load(name)})


def test_all_eight_email_types_generate_for_allowed_fit() -> None:
    response = generate_emails(_request("sample_strategy_sources.json"))
    assert response.blocked is False
    produced = {email.email_type for email in response.emails}
    assert produced == set(EMAIL_TYPES)
    assert len(response.emails) == 8


def test_every_subject_within_limit() -> None:
    response = generate_emails(_request("sample_strategy_sources.json"))
    for email in response.emails:
        assert len(email.subject) <= 50


def test_every_body_word_count_in_range() -> None:
    response = generate_emails(_request("sample_strategy_sources.json"))
    for email in response.emails:
        words = count_words(email.body)
        assert 100 <= words <= 300
        assert email.word_count == words


def test_every_email_has_greeting_and_closing() -> None:
    response = generate_emails(_request("sample_strategy_sources.json"))
    for email in response.emails:
        assert email.greeting.strip()
        assert email.closing.strip()


def test_placeholders_are_bracketed() -> None:
    response = generate_emails(_request("sample_strategy_sources.json"))
    for email in response.emails:
        for placeholder in email.placeholders:
            assert placeholder.strip().startswith("[")
            assert placeholder.strip().endswith("]")


def test_no_email_mentions_non_selected_project() -> None:
    response = generate_emails(_request("sample_strategy_sources.json"))
    for email in response.emails:
        for name in email.selected_project_names:
            assert name.strip().lower() in RESUME_PROJECTS


def test_company_and_title_match_source() -> None:
    response = generate_emails(_request("sample_strategy_sources.json"))
    for email in response.emails:
        assert email.company_name == "Pond & Company"
        assert email.job_title == "AI Engineer"
        assert email.validation_result.is_valid


def test_low_fit_blocks_apply_oriented_submission_email() -> None:
    response = generate_emails(_request("sample_low_fit_strategy_sources.json"))
    produced = {email.email_type for email in response.emails}
    assert "application_submission" not in produced
    assert "referral_request" not in produced
    assert "application_submission" in response.blocked_email_types
    assert produced <= {"networking", "alumni_outreach"}
    for email in response.emails:
        assert email.validation_result.is_valid


def test_specific_email_type_selection() -> None:
    response = generate_emails(
        _request("sample_strategy_sources.json"),
        email_types=["recruiter_follow_up"],
    )
    assert [email.email_type for email in response.emails] == ["recruiter_follow_up"]
