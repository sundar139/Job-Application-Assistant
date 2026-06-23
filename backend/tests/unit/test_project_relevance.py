from pathlib import Path

from app.models.jd import JDExtraction
from app.models.project import ProjectExtraction
from app.services.extraction.projects_parser import parse_projects_text
from app.services.scoring.project_relevance import score_project_relevance

FIXTURES_ROOT = Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures"


def _sample_jd() -> JDExtraction:
    return JDExtraction(
        required_skills=["Python", "RAG", "LLM APIs"],
        required_tools=["LangChain", "Vector DB"],
        responsibilities=[
            "Build AI-enabled enterprise applications",
            "Design and maintain LLM workflows",
        ],
        domain_requirements=["Healthcare", "Enterprise Applications"],
    )


def test_project_relevance_scores_all_projects() -> None:
    source = (FIXTURES_ROOT / "sample_projects.md").read_text(encoding="utf-8")
    projects = parse_projects_text(source)

    scores, _ = score_project_relevance(_sample_jd(), projects)
    assert len(scores) == 5


def test_project_relevance_ranking_is_deterministic() -> None:
    source = (FIXTURES_ROOT / "sample_projects.md").read_text(encoding="utf-8")
    projects = parse_projects_text(source)

    first, _ = score_project_relevance(_sample_jd(), projects)
    second, _ = score_project_relevance(_sample_jd(), projects)
    assert [item.project_name for item in first] == [item.project_name for item in second]


def test_top_project_is_ai_rag_related() -> None:
    source = (FIXTURES_ROOT / "sample_projects.md").read_text(encoding="utf-8")
    projects = parse_projects_text(source)
    ranked, _ = score_project_relevance(_sample_jd(), projects)

    assert ranked[0].project_name in {
        "Claims Triage Copilot",
        "Contract Intelligence Assistant",
    }


def test_github_urls_are_copied_verbatim() -> None:
    source = (FIXTURES_ROOT / "sample_projects.md").read_text(encoding="utf-8")
    projects = parse_projects_text(source)

    ranked, _ = score_project_relevance(_sample_jd(), projects)
    for item in ranked:
        matching_project = next(
            project for project in projects if project.name == item.project_name
        )
        assert item.github_url == matching_project.github_url


def test_missing_metrics_and_missing_github_are_not_fabricated() -> None:
    projects = [
        ProjectExtraction(
            name="No Metrics Project",
            role="Engineer",
            tech_stack=["Python"],
            github_url=None,
            domain="Enterprise Applications",
            metrics=[],
            source_descriptions=["Built deterministic extraction services."],
        )
    ]

    ranked, warnings = score_project_relevance(_sample_jd(), projects)
    assert ranked[0].github_url is None
    assert ranked[0].measurable_impact_score < 50.0
    assert warnings
