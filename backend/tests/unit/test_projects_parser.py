import json
from pathlib import Path

from app.models.project import ProjectExtraction
from app.services.extraction.projects_parser import parse_projects_text

FIXTURES_ROOT = Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures"


def test_projects_parser_returns_one_object_per_project() -> None:
    source = (FIXTURES_ROOT / "sample_projects.md").read_text(encoding="utf-8")
    expected = json.loads(
        (FIXTURES_ROOT / "expected" / "projects.expected.json").read_text(encoding="utf-8")
    )

    parsed = parse_projects_text(source)

    assert len(parsed) == len(expected["project_names"])
    assert [item.name for item in parsed] == expected["project_names"]


def test_projects_parser_preserves_github_links_verbatim() -> None:
    source = (FIXTURES_ROOT / "sample_projects.md").read_text(encoding="utf-8")
    expected = json.loads(
        (FIXTURES_ROOT / "expected" / "projects.expected.json").read_text(encoding="utf-8")
    )

    parsed = parse_projects_text(source)
    links = [item.github_url for item in parsed]
    assert links == expected["github_urls"]


def test_projects_parser_extracts_metrics_only_when_present() -> None:
    source = (FIXTURES_ROOT / "sample_projects.md").read_text(encoding="utf-8")
    parsed = parse_projects_text(source)

    metrics = [metric for item in parsed for metric in item.metrics]
    assert any("27%" in value for value in metrics)
    assert not any("invented" in value.lower() for value in metrics)


def test_projects_output_validates_with_pydantic() -> None:
    source = (FIXTURES_ROOT / "sample_projects.md").read_text(encoding="utf-8")
    parsed = parse_projects_text(source)

    validated = [ProjectExtraction.model_validate(item.model_dump()) for item in parsed]
    assert len(validated) == 5
