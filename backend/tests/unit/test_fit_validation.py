import json

import pytest
from pydantic import ValidationError

from app.models.fit import (
    DimensionScore,
    FitReport,
    MatchedItem,
    MatchEvidence,
    MissingItem,
    ProjectRelevanceScore,
)
from app.validators.fit_validation import export_fit_schemas


def _base_dimension(name: str, weight: float, raw_score: float) -> DimensionScore:
    return DimensionScore(
        name=name,
        weight=weight,
        raw_score=raw_score,
        weighted_score=(raw_score * weight) / 100.0,
        matched_items=[
            MatchedItem(
                item="Python",
                evidence=[MatchEvidence(field_name="skills", source_value="Python")],
            )
        ],
        missing_items=[MissingItem(item="Kubernetes", reason="not found")],
        explanation="deterministic check",
    )


def _base_project(score: float = 70.0, name: str = "Project One") -> ProjectRelevanceScore:
    return ProjectRelevanceScore(
        project_name=name,
        github_url="https://github.com/example/project-one",
        overall_score=score,
        tool_skill_overlap_score=70.0,
        responsibility_overlap_score=70.0,
        domain_similarity_score=70.0,
        scale_complexity_score=70.0,
        measurable_impact_score=70.0,
        matched_skills=["Python"],
        matched_responsibilities=["Build APIs"],
        matched_domains=["Enterprise Applications"],
        evidence=[MatchEvidence(field_name="projects", source_value="Python")],
        ranking_reason="strong overlap",
    )


def _build_valid_report(overall: float = 70.0) -> FitReport:
    dimensions = [
        _base_dimension("skills_tools", 40.0, 70.0),
        _base_dimension("project_relevance", 20.0, 70.0),
        _base_dimension("experience_seniority", 15.0, 70.0),
        _base_dimension("domain_relevance", 10.0, 70.0),
        _base_dimension("education_location_authorization", 10.0, 70.0),
        _base_dimension("soft_skills_leadership", 5.0, 70.0),
    ]
    if overall != 70.0:
        scale = overall / 70.0
        for dimension in dimensions:
            dimension.weighted_score = round(dimension.weighted_score * scale, 2)
            dimension.raw_score = round(dimension.raw_score * scale, 2)

    band = "borderline_fit"
    recommendation = "selective_application"
    resume_allowed = True
    cover_allowed = True
    if overall < 60.0:
        band = "low_fit"
        recommendation = "upskill_first"
        resume_allowed = False
        cover_allowed = False
    elif overall >= 75.0 and overall < 85.0:
        band = "good_fit"
        recommendation = "apply"
    elif overall >= 85.0:
        band = "strong_fit"
        recommendation = "apply_with_networking"

    projects = [_base_project(name=f"Project {idx}") for idx in range(1, 6)]
    top_projects = projects[:4] if overall >= 60.0 else []

    return FitReport(
        overall_score=overall,
        score_band=band,
        recommendation=recommendation,
        resume_generation_allowed=resume_allowed,
        cover_letter_generation_allowed=cover_allowed,
        dimension_scores=dimensions,
        strengths=["Python alignment"],
        critical_gaps=["Kubernetes"],
        reality_check="Deterministic result from structured inputs.",
        action_plan=["Close required skill gaps."],
        timeline_estimate="3-6 weeks" if overall < 60.0 else None,
        project_relevance_scores=projects,
        top_project_candidates=top_projects,
        warnings=[],
        evidence=[MatchEvidence(field_name="skills", source_value="Python")],
    )


def test_schema_files_are_valid_json() -> None:
    exported = export_fit_schemas()
    assert "fit_report.schema.json" in exported
    assert "project_relevance.schema.json" in exported

    for path in exported.values():
        parsed = json.loads(path.read_text(encoding="utf-8"))
        assert isinstance(parsed, dict)
        assert "type" in parsed


def test_score_bounds_enforced() -> None:
    with pytest.raises(ValidationError):
        _base_project(score=120.0)


def test_dimension_weight_sum_enforced() -> None:
    report = _build_valid_report()
    report.dimension_scores[0].weight = 39.0
    with pytest.raises(ValidationError):
        FitReport.model_validate(report.model_dump())


def test_low_fit_generation_blocking_enforced() -> None:
    report = _build_valid_report(overall=50.0)
    report.resume_generation_allowed = True
    with pytest.raises(ValidationError):
        FitReport.model_validate(report.model_dump())


def test_top_project_candidate_count_validation() -> None:
    report = _build_valid_report(overall=75.0)
    report.top_project_candidates = report.top_project_candidates[:3]
    with pytest.raises(ValidationError):
        FitReport.model_validate(report.model_dump())
