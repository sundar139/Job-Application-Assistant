"""Regression: generated emails stay consistent with resume and cover letter facts."""

import json
from pathlib import Path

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


def _request(name: str) -> StrategyGenerationRequest:
    payload = json.loads((STRATEGY_FIXTURES / name).read_text(encoding="utf-8"))
    return StrategyGenerationRequest.model_validate({"chat_id": None, **payload})


def test_company_and_title_match_across_all_emails() -> None:
    response = generate_emails(_request("sample_strategy_sources.json"))
    for email in response.emails:
        assert email.company_name == "Pond & Company"
        assert email.job_title == "AI Engineer"
        assert "Pond & Company" in email.body
        assert email.validation_result.is_valid


def test_emails_only_reference_selected_projects() -> None:
    response = generate_emails(_request("sample_strategy_sources.json"))
    for email in response.emails:
        for name in email.selected_project_names:
            assert name.strip().lower() in RESUME_PROJECTS


def test_same_four_projects_used_for_every_email() -> None:
    response = generate_emails(_request("sample_strategy_sources.json"))
    for email in response.emails:
        assert {name.lower() for name in email.selected_project_names} == RESUME_PROJECTS
