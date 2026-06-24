"""Regression: email subject and body length constraints are always enforced."""

import json
from pathlib import Path

import pytest

from app.models.email import (
    BODY_MAX_WORDS,
    BODY_MIN_WORDS,
    SUBJECT_MAX_LENGTH,
    EmailContent,
    count_words,
)
from app.models.strategy import StrategyGenerationRequest
from app.services.strategy.email_generator import generate_emails

STRATEGY_FIXTURES = (
    Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures" / "strategy"
)


def _load(name: str) -> dict:
    return json.loads((STRATEGY_FIXTURES / name).read_text(encoding="utf-8"))


def _request(name: str) -> StrategyGenerationRequest:
    return StrategyGenerationRequest.model_validate({"chat_id": None, **_load(name)})


def test_generated_emails_obey_length_constraints() -> None:
    for fixture in (
        "sample_strategy_sources.json",
        "sample_low_fit_strategy_sources.json",
    ):
        response = generate_emails(_request(fixture))
        for email in response.emails:
            assert len(email.subject) <= SUBJECT_MAX_LENGTH
            words = count_words(email.body)
            assert BODY_MIN_WORDS <= words <= BODY_MAX_WORDS
            assert email.word_count == words


def test_overlong_subject_is_rejected() -> None:
    payload = _load("sample_email_with_overlong_subject.json")
    with pytest.raises(ValueError):
        EmailContent.model_validate(payload)


def test_short_body_is_rejected() -> None:
    payload = _load("sample_email_with_short_body.json")
    with pytest.raises(ValueError):
        EmailContent.model_validate(payload)
