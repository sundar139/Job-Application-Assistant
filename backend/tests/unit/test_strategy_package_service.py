import json
from pathlib import Path

from sqlalchemy.orm import Session

from app.models.chat import ChatCreate
from app.models.strategy import StrategyGenerationRequest
from app.services.chat_service import create_chat
from app.services.strategy.strategy_package_service import (
    build_strategy_package,
    generate_and_persist_strategy_package,
    get_latest_strategy_package,
    list_generated_emails,
)

STRATEGY_FIXTURES = (
    Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures" / "strategy"
)


def _load(name: str) -> dict:
    return json.loads((STRATEGY_FIXTURES / name).read_text(encoding="utf-8"))


def _request(chat_id: str, name: str) -> StrategyGenerationRequest:
    return StrategyGenerationRequest.model_validate({"chat_id": chat_id, **_load(name)})


def _chat(db: Session) -> str:
    return create_chat(db, ChatCreate(company_name="Pond & Company", job_title="AI Engineer")).id


def test_build_strategy_package_for_allowed_fit() -> None:
    request = StrategyGenerationRequest.model_validate(
        {"chat_id": None, **_load("sample_strategy_sources.json")}
    )
    response = build_strategy_package(request)
    assert response.blocked is False
    package = response.strategy_package
    assert package is not None
    assert package.application_strategy.application_recommendation == "apply"
    assert len(package.emails) == 8


def test_strategy_package_persists_and_loads(db_session: Session) -> None:
    chat_id = _chat(db_session)
    response = generate_and_persist_strategy_package(
        db_session, _request(chat_id, "sample_strategy_sources.json")
    )
    assert response.strategy_package is not None

    latest = get_latest_strategy_package(db_session, chat_id)
    assert latest is not None
    assert latest.company_name == "Pond & Company"
    assert len(latest.emails) == 8

    emails = list_generated_emails(db_session, chat_id)
    assert len(emails) == 8


def test_low_fit_package_omits_apply_recommendation(db_session: Session) -> None:
    chat_id = _chat(db_session)
    response = generate_and_persist_strategy_package(
        db_session, _request(chat_id, "sample_low_fit_strategy_sources.json")
    )
    package = response.strategy_package
    assert package is not None
    assert (
        package.application_strategy.application_recommendation
        == "do_not_apply_upskill_first"
    )
    produced = {email.email_type for email in package.emails}
    assert "application_submission" not in produced
    assert "referral_request" not in produced
