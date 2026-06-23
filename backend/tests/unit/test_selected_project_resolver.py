import json
from pathlib import Path

import pytest

from app.models.fit import FitReport
from app.models.project import ProjectExtraction
from app.services.resume.selected_project_resolver import resolve_selected_projects

FIT_FIXTURES = Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures" / "fit"


def _load_fit_report(score: float = 80.0) -> FitReport:
    scale = score / 80.0
    payload = {
        "overall_score": score,
        "score_band": "good_fit" if score >= 75 else "borderline_fit",
        "recommendation": "apply" if score >= 75 else "selective_application",
        "resume_generation_allowed": score >= 60,
        "cover_letter_generation_allowed": score >= 60,
        "dimension_scores": [
            {
                "name": "Essential skills and tools alignment",
                "weight": 40.0,
                    "raw_score": round(80.0 * scale, 2),
                    "weighted_score": round(32.0 * scale, 2),
                "matched_items": [],
                "missing_items": [],
                "explanation": "ok",
            },
            {
                "name": "Project relevance",
                "weight": 20.0,
                    "raw_score": round(80.0 * scale, 2),
                    "weighted_score": round(16.0 * scale, 2),
                "matched_items": [],
                "missing_items": [],
                "explanation": "ok",
            },
            {
                "name": "Experience and seniority alignment",
                "weight": 15.0,
                    "raw_score": round(80.0 * scale, 2),
                    "weighted_score": round(12.0 * scale, 2),
                "matched_items": [],
                "missing_items": [],
                "explanation": "ok",
            },
            {
                "name": "Domain and industry relevance",
                "weight": 10.0,
                    "raw_score": round(80.0 * scale, 2),
                    "weighted_score": round(8.0 * scale, 2),
                "matched_items": [],
                "missing_items": [],
                "explanation": "ok",
            },
            {
                "name": "Education, location, and work authorization fit",
                "weight": 10.0,
                    "raw_score": round(80.0 * scale, 2),
                    "weighted_score": round(8.0 * scale, 2),
                "matched_items": [],
                "missing_items": [],
                "explanation": "ok",
            },
            {
                "name": "Soft skills, leadership, and communication evidence",
                "weight": 5.0,
                    "raw_score": round(80.0 * scale, 2),
                    "weighted_score": round(4.0 * scale, 2),
                "matched_items": [],
                "missing_items": [],
                "explanation": "ok",
            },
        ],
        "strengths": [],
        "critical_gaps": [],
        "reality_check": "deterministic",
        "action_plan": [],
        "timeline_estimate": None,
        "project_relevance_scores": [
            {
                "project_name": "Claims Triage Copilot",
                "github_url": "https://github.com/example/claims-triage-copilot",
                "overall_score": 91.0,
                "tool_skill_overlap_score": 91.0,
                "responsibility_overlap_score": 91.0,
                "domain_similarity_score": 91.0,
                "scale_complexity_score": 91.0,
                "measurable_impact_score": 91.0,
                "matched_skills": [],
                "matched_responsibilities": [],
                "matched_domains": [],
                "evidence": [],
                "ranking_reason": "top",
                "warnings": [],
            },
            {
                "project_name": "Contract Intelligence Assistant",
                "github_url": "https://github.com/example/contract-intelligence-assistant",
                "overall_score": 89.0,
                "tool_skill_overlap_score": 89.0,
                "responsibility_overlap_score": 89.0,
                "domain_similarity_score": 89.0,
                "scale_complexity_score": 89.0,
                "measurable_impact_score": 89.0,
                "matched_skills": [],
                "matched_responsibilities": [],
                "matched_domains": [],
                "evidence": [],
                "ranking_reason": "top",
                "warnings": [],
            },
            {
                "project_name": "Interview Prep Knowledge Graph",
                "github_url": "https://github.com/example/interview-prep-kg",
                "overall_score": 81.0,
                "tool_skill_overlap_score": 81.0,
                "responsibility_overlap_score": 81.0,
                "domain_similarity_score": 81.0,
                "scale_complexity_score": 81.0,
                "measurable_impact_score": 81.0,
                "matched_skills": [],
                "matched_responsibilities": [],
                "matched_domains": [],
                "evidence": [],
                "ranking_reason": "top",
                "warnings": [],
            },
            {
                "project_name": "Treasury Forecast Workbench",
                "github_url": "https://github.com/example/treasury-forecast-workbench",
                "overall_score": 79.0,
                "tool_skill_overlap_score": 79.0,
                "responsibility_overlap_score": 79.0,
                "domain_similarity_score": 79.0,
                "scale_complexity_score": 79.0,
                "measurable_impact_score": 79.0,
                "matched_skills": [],
                "matched_responsibilities": [],
                "matched_domains": [],
                "evidence": [],
                "ranking_reason": "top",
                "warnings": [],
            },
            {
                "project_name": "Incident Narrative Analyzer",
                "github_url": "https://github.com/example/incident-narrative-analyzer",
                "overall_score": 70.0,
                "tool_skill_overlap_score": 70.0,
                "responsibility_overlap_score": 70.0,
                "domain_similarity_score": 70.0,
                "scale_complexity_score": 70.0,
                "measurable_impact_score": 70.0,
                "matched_skills": [],
                "matched_responsibilities": [],
                "matched_domains": [],
                "evidence": [],
                "ranking_reason": "backup",
                "warnings": [],
            },
        ],
        "top_project_candidates": [
            {
                "project_name": "Claims Triage Copilot",
                "github_url": "https://github.com/example/claims-triage-copilot",
                "overall_score": 91.0,
                "tool_skill_overlap_score": 91.0,
                "responsibility_overlap_score": 91.0,
                "domain_similarity_score": 91.0,
                "scale_complexity_score": 91.0,
                "measurable_impact_score": 91.0,
                "matched_skills": [],
                "matched_responsibilities": [],
                "matched_domains": [],
                "evidence": [],
                "ranking_reason": "top",
                "warnings": [],
            },
            {
                "project_name": "Contract Intelligence Assistant",
                "github_url": "https://github.com/example/contract-intelligence-assistant",
                "overall_score": 89.0,
                "tool_skill_overlap_score": 89.0,
                "responsibility_overlap_score": 89.0,
                "domain_similarity_score": 89.0,
                "scale_complexity_score": 89.0,
                "measurable_impact_score": 89.0,
                "matched_skills": [],
                "matched_responsibilities": [],
                "matched_domains": [],
                "evidence": [],
                "ranking_reason": "top",
                "warnings": [],
            },
            {
                "project_name": "Interview Prep Knowledge Graph",
                "github_url": "https://github.com/example/interview-prep-kg",
                "overall_score": 81.0,
                "tool_skill_overlap_score": 81.0,
                "responsibility_overlap_score": 81.0,
                "domain_similarity_score": 81.0,
                "scale_complexity_score": 81.0,
                "measurable_impact_score": 81.0,
                "matched_skills": [],
                "matched_responsibilities": [],
                "matched_domains": [],
                "evidence": [],
                "ranking_reason": "top",
                "warnings": [],
            },
            {
                "project_name": "Treasury Forecast Workbench",
                "github_url": "https://github.com/example/treasury-forecast-workbench",
                "overall_score": 79.0,
                "tool_skill_overlap_score": 79.0,
                "responsibility_overlap_score": 79.0,
                "domain_similarity_score": 79.0,
                "scale_complexity_score": 79.0,
                "measurable_impact_score": 79.0,
                "matched_skills": [],
                "matched_responsibilities": [],
                "matched_domains": [],
                "evidence": [],
                "ranking_reason": "top",
                "warnings": [],
            },
        ],
        "warnings": [],
        "evidence": [],
    }
    return FitReport.model_validate(payload)


def _load_projects() -> list[ProjectExtraction]:
    payload = json.loads((FIT_FIXTURES / "high_fit_projects.json").read_text(encoding="utf-8"))
    return [ProjectExtraction.model_validate(item) for item in payload]


def test_resolver_returns_exactly_four_projects_from_fit_report() -> None:
    resolved = resolve_selected_projects(_load_fit_report(), _load_projects())
    assert len(resolved) == 4


def test_more_than_four_source_projects_still_returns_four() -> None:
    source = _load_projects()
    assert len(source) > 4
    resolved = resolve_selected_projects(_load_fit_report(), source)
    assert len(resolved) == 4


def test_fewer_than_four_projects_fails_cleanly() -> None:
    with pytest.raises(ValueError, match="At least 4 source projects"):
        resolve_selected_projects(_load_fit_report(), _load_projects()[:3])


def test_github_links_are_copied_verbatim_from_source_projects() -> None:
    source = _load_projects()
    source_map = {item.name: item.github_url for item in source}

    resolved = resolve_selected_projects(_load_fit_report(), source)
    for item in resolved:
        assert item.project.github_url == source_map[item.project.name]


def test_ranking_order_is_deterministic() -> None:
    first = resolve_selected_projects(_load_fit_report(), _load_projects())
    second = resolve_selected_projects(_load_fit_report(), _load_projects())
    assert [item.project.name for item in first] == [item.project.name for item in second]


def test_resolver_does_not_create_fake_project() -> None:
    fit_report = _load_fit_report()
    fit_report.top_project_candidates[0].project_name = "Nonexistent Project"
    fit_report.top_project_candidates = fit_report.top_project_candidates[:4]

    resolved = resolve_selected_projects(fit_report, _load_projects())
    names = [item.project.name for item in resolved]
    assert "Nonexistent Project" not in names
