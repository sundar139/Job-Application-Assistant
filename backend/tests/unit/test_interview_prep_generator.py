import json
from pathlib import Path

from app.models.strategy import StrategyGenerationRequest
from app.services.strategy.interview_prep_generator import generate_interview_prep

STRATEGY_FIXTURES = (
    Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures" / "strategy"
)
SELECTED_PROJECTS = {
    "Claims Triage Copilot",
    "Contract Intelligence Assistant",
    "Incident Narrative Analyzer",
    "Interview Prep Knowledge Graph",
}


def _load(name: str) -> dict:
    return json.loads((STRATEGY_FIXTURES / name).read_text(encoding="utf-8"))


def _request(name: str = "sample_strategy_sources.json") -> StrategyGenerationRequest:
    return StrategyGenerationRequest.model_validate({"chat_id": None, **_load(name)})


def test_project_deep_dive_references_selected_projects_only() -> None:
    prep = generate_interview_prep(_request())
    assert len(prep.project_deep_dive_questions) == 4
    for question in prep.project_deep_dive_questions:
        assert any(name in question for name in SELECTED_PROJECTS)


def test_risk_questions_present_for_critical_gaps() -> None:
    payload = _load("sample_strategy_sources.json")
    payload["fit_report"] = {
        **payload["fit_report"],
        "critical_gaps": ["Production Kubernetes experience"],
    }
    request = StrategyGenerationRequest.model_validate({"chat_id": None, **payload})
    prep = generate_interview_prep(request)
    assert any("kubernetes" in q.lower() for q in prep.risk_questions)


def test_company_questions_reference_only_jd_company() -> None:
    prep = generate_interview_prep(_request())
    blob = " ".join(prep.company_role_questions)
    assert "Pond & Company" in blob
    assert "Google" not in blob


def test_required_sections_are_populated() -> None:
    prep = generate_interview_prep(_request())
    assert prep.likely_screening_questions
    assert prep.technical_questions
    assert prep.behavioral_questions
    assert prep.questions_to_ask_interviewer
    assert prep.preparation_checklist
