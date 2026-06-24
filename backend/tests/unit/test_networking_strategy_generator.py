from app.models.networking import NetworkingGenerationRequest
from app.services.networking.networking_strategy_generator import (
    PRIORITY_ORDER,
    generate_networking_strategy,
)
from app.validators.networking_validation import validate_networking_strategy


def _strategy(**overrides):
    defaults = dict(
        company_name="Pond & Company",
        job_title="AI Engineer",
        role_keywords=["Machine Learning Engineer"],
        has_ksu_education=True,
    )
    defaults.update(overrides)
    return generate_networking_strategy(NetworkingGenerationRequest(**defaults))


def test_who_to_search_for_includes_required_roles() -> None:
    strategy = _strategy()
    blob = " ".join(strategy.who_to_search_for).lower()
    for role in ["recruiter", "talent acquisition", "hiring manager", "alumni"]:
        assert role in blob


def test_priority_order_is_deterministic() -> None:
    assert _strategy().priority_order == PRIORITY_ORDER


def test_message_templates_present() -> None:
    strategy = _strategy()
    assert strategy.message_templates
    blob = " ".join(t.body for t in strategy.message_templates)
    assert "[Contact Name]" in blob or "[Recruiter Name]" in blob


def test_follow_up_timeline_is_generated() -> None:
    strategy = _strategy()
    assert len(strategy.follow_up_timeline) >= 3


def test_manual_only_warning_present() -> None:
    strategy = _strategy()
    assert strategy.warnings
    assert any("manual" in w.lower() for w in strategy.warnings)


def test_strategy_passes_networking_validation() -> None:
    strategy = _strategy()
    assert validate_networking_strategy(strategy) == []
