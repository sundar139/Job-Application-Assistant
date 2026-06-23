import json
from pathlib import Path

from app.models.experience import ExperienceRoleExtraction
from app.models.jd import JDExtraction
from app.models.profile import ProfileExtraction
from app.models.project import ProjectExtraction
from app.services.scoring.fit_scorer import generate_fit_report
from app.services.scoring.gap_analyzer import (
    analyze_fit_gaps,
    build_low_fit_action_plan,
)
from app.services.scoring.recommendation_engine import build_recommendation_decision

FIT_FIXTURES = Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures" / "fit"


def _load_jd(name: str) -> JDExtraction:
    payload = json.loads((FIT_FIXTURES / name).read_text(encoding="utf-8"))
    return JDExtraction.model_validate(payload)


def _load_profile() -> ProfileExtraction:
    payload = json.loads((FIT_FIXTURES / "high_fit_profile.json").read_text(encoding="utf-8"))
    return ProfileExtraction.model_validate(payload)


def _load_projects() -> list[ProjectExtraction]:
    payload = json.loads((FIT_FIXTURES / "high_fit_projects.json").read_text(encoding="utf-8"))
    return [ProjectExtraction.model_validate(item) for item in payload]


def _load_experience() -> list[ExperienceRoleExtraction]:
    payload = json.loads((FIT_FIXTURES / "high_fit_experience.json").read_text(encoding="utf-8"))
    return [ExperienceRoleExtraction.model_validate(item) for item in payload]


def test_gap_analysis_groups_low_fit_gaps() -> None:
    report = generate_fit_report(
        job_description=_load_jd("low_fit_jd.json"),
        profile=_load_profile(),
        projects=_load_projects(),
        experience=_load_experience(),
    )

    analysis = analyze_fit_gaps(report)
    assert "Rust" in analysis.critical_gaps
    assert "skills_tools" in analysis.grouped_gaps
    assert analysis.timeline_estimate in {"3-6 weeks", "2-4 months"}


def test_action_plan_is_created_per_gap_category() -> None:
    report = generate_fit_report(
        job_description=_load_jd("low_fit_jd.json"),
        profile=_load_profile(),
        projects=_load_projects(),
        experience=_load_experience(),
    )
    analysis = analyze_fit_gaps(report)
    action_plan = build_low_fit_action_plan(analysis)

    assert len(action_plan) >= 1
    assert all(plan.actions for plan in action_plan)


def test_recommendation_decision_keeps_low_fit_blocking() -> None:
    report = generate_fit_report(
        job_description=_load_jd("low_fit_jd.json"),
        profile=_load_profile(),
        projects=_load_projects(),
        experience=_load_experience(),
    )
    analysis = analyze_fit_gaps(report)
    decision = build_recommendation_decision(report, analysis)

    assert decision.score_band == "low_fit"
    assert decision.resume_generation_allowed is False
    assert decision.cover_letter_generation_allowed is False
    assert any("blocks generation" in note.lower() for note in decision.risk_notes)