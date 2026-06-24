"""Regression: low-fit roles never produce apply-oriented strategy or emails."""

import json
from pathlib import Path

from app.models.strategy import StrategyGenerationRequest
from app.services.strategy.application_strategy_generator import (
    generate_application_strategy,
)
from app.services.strategy.email_generator import generate_emails
from app.services.strategy.strategy_package_service import build_strategy_package

STRATEGY_FIXTURES = (
    Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures" / "strategy"
)


def _request(name: str) -> StrategyGenerationRequest:
    payload = json.loads((STRATEGY_FIXTURES / name).read_text(encoding="utf-8"))
    return StrategyGenerationRequest.model_validate({"chat_id": None, **payload})


def test_low_fit_strategy_does_not_recommend_apply() -> None:
    strategy = generate_application_strategy(
        _request("sample_low_fit_strategy_sources.json")
    )
    assert strategy.application_recommendation == "do_not_apply_upskill_first"


def test_low_fit_blocks_apply_oriented_emails() -> None:
    response = generate_emails(_request("sample_low_fit_strategy_sources.json"))
    produced = {email.email_type for email in response.emails}
    assert "application_submission" not in produced
    assert "referral_request" not in produced
    assert "application_submission" in response.blocked_email_types


def test_low_fit_package_omits_submission_email() -> None:
    response = build_strategy_package(_request("sample_low_fit_strategy_sources.json"))
    package = response.strategy_package
    assert package is not None
    assert (
        package.application_strategy.application_recommendation
        == "do_not_apply_upskill_first"
    )
    produced = {email.email_type for email in package.emails}
    assert "application_submission" not in produced
