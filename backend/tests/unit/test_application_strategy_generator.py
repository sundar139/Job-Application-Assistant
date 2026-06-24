import json
from pathlib import Path

from app.models.fit import (
    DimensionScore,
    FitReport,
    recommendation_for,
    score_band_for,
)
from app.models.strategy import StrategyGenerationRequest
from app.services.strategy.application_strategy_generator import (
    generate_application_strategy,
)

STRATEGY_FIXTURES = (
    Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures" / "strategy"
)


def _load(name: str) -> dict:
    return json.loads((STRATEGY_FIXTURES / name).read_text(encoding="utf-8"))


def _fit_report(score: float, *, gaps: list[str] | None = None) -> FitReport:
    band = score_band_for(score)
    allowed = score >= 60.0
    return FitReport(
        overall_score=score,
        score_band=band,
        recommendation=recommendation_for(score),
        resume_generation_allowed=allowed,
        cover_letter_generation_allowed=allowed,
        dimension_scores=[
            DimensionScore(
                name="overall",
                weight=100.0,
                raw_score=score,
                weighted_score=score,
                explanation="synthetic dimension",
            )
        ],
        strengths=["Strong Python and FastAPI delivery"],
        critical_gaps=gaps if gaps is not None else [],
        reality_check="Synthetic fit report for testing.",
    )


def _request(score: float, *, gaps: list[str] | None = None) -> StrategyGenerationRequest:
    payload = _load("sample_strategy_sources.json")
    payload["fit_report"] = _fit_report(score, gaps=gaps).model_dump(mode="json")
    return StrategyGenerationRequest.model_validate({"chat_id": None, **payload})


def test_low_fit_strategy_never_recommends_apply() -> None:
    strategy = generate_application_strategy(_request(40.0, gaps=["Kubernetes at scale"]))
    assert strategy.application_recommendation == "do_not_apply_upskill_first"
    assert "Do not submit an application yet." in strategy.submission_plan
    assert any("upskill" in w.lower() or "below 60" in w.lower() for w in strategy.warnings)


def test_borderline_strategy_includes_risk_notes() -> None:
    strategy = generate_application_strategy(_request(68.0))
    assert strategy.application_recommendation == "selective_application"
    assert any("borderline" in note.lower() for note in strategy.risks_and_gaps)
    assert any("borderline" in w.lower() for w in strategy.warnings)


def test_good_fit_strategy_recommends_apply() -> None:
    strategy = generate_application_strategy(_request(79.0))
    assert strategy.application_recommendation == "apply"
    assert strategy.materials_checklist


def test_strong_fit_strategy_includes_networking_support() -> None:
    strategy = generate_application_strategy(_request(90.0))
    assert strategy.application_recommendation == "apply_with_networking"
    assert "networking" in strategy.networking_plan_summary.lower()


def test_strategy_references_selected_projects() -> None:
    strategy = generate_application_strategy(_request(79.0))
    sources = {item.source_value for item in strategy.evidence_sources}
    assert "Claims Triage Copilot" in sources
