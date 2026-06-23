import json
from pathlib import Path

from app.models.experience import ExperienceRoleExtraction
from app.services.extraction.experience_parser import parse_experience_text

FIXTURES_ROOT = Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures"


def test_experience_parser_extracts_all_roles_exactly() -> None:
    source = (FIXTURES_ROOT / "sample_experience.md").read_text(encoding="utf-8")
    expected = json.loads(
        (FIXTURES_ROOT / "expected" / "experience.expected.json").read_text(encoding="utf-8")
    )

    parsed = parse_experience_text(source)

    assert len(parsed) == len(expected["roles"])
    for idx, role in enumerate(parsed):
        assert role.company == expected["roles"][idx]["company"]
        assert role.title == expected["roles"][idx]["title"]
        assert role.dates == expected["roles"][idx]["dates"]


def test_experience_parser_preserves_bullets_without_invented_metrics() -> None:
    source = (FIXTURES_ROOT / "sample_experience.md").read_text(encoding="utf-8")
    parsed = parse_experience_text(source)

    all_bullets = [bullet for role in parsed for bullet in role.bullets]
    assert any("32% reduction" in bullet for bullet in all_bullets)
    assert not any("invented" in bullet.lower() for bullet in all_bullets)


def test_experience_output_validates_with_pydantic() -> None:
    source = (FIXTURES_ROOT / "sample_experience.md").read_text(encoding="utf-8")
    parsed = parse_experience_text(source)

    validated = [ExperienceRoleExtraction.model_validate(item.model_dump()) for item in parsed]
    assert len(validated) == 3
