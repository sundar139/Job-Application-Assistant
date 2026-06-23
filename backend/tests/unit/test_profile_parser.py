import json
from pathlib import Path

from app.models.profile import ProfileExtraction
from app.services.extraction.profile_parser import parse_profile_text

FIXTURES_ROOT = Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures"


def test_profile_parser_extracts_three_experience_roles_exactly() -> None:
    source = (FIXTURES_ROOT / "sample_resume_profile.md").read_text(encoding="utf-8")
    expected = json.loads(
        (FIXTURES_ROOT / "expected" / "profile.expected.json").read_text(encoding="utf-8")
    )

    parsed = parse_profile_text(source)

    assert parsed.contact.name == expected["name"]
    assert len(parsed.experience_roles) == 3

    for idx, role in enumerate(parsed.experience_roles):
        assert role.employer == expected["experience_roles"][idx]["employer"]
        assert role.title == expected["experience_roles"][idx]["title"]
        assert role.dates == expected["experience_roles"][idx]["dates"]


def test_profile_without_certifications_returns_empty_list() -> None:
    source = (FIXTURES_ROOT / "sample_profile_without_certifications.md").read_text(
        encoding="utf-8"
    )
    parsed = parse_profile_text(source)
    assert parsed.certifications == []


def test_profile_output_validates_and_does_not_fabricate_degree_or_certs() -> None:
    source = (FIXTURES_ROOT / "sample_resume_profile.md").read_text(encoding="utf-8")
    parsed = parse_profile_text(source)

    validated = ProfileExtraction.model_validate(parsed.model_dump())
    assert validated.education
    assert any(
        "Bachelor of Science in Computer Science" in edu.degree
        for edu in validated.education
    )
    assert "TensorFlow Developer Certificate" in validated.certifications
