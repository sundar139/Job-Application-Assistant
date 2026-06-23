import json
from pathlib import Path

from app.services.extraction.experience_parser import parse_experience_text
from app.services.extraction.jd_parser import parse_jd_text
from app.services.extraction.profile_parser import parse_profile_text
from app.services.extraction.projects_parser import parse_projects_text

FIXTURES_ROOT = Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures"
EXPECTED_ROOT = FIXTURES_ROOT / "expected"


def test_expected_structured_fixture_files_exist() -> None:
    required = [
        EXPECTED_ROOT / "jd_pond_company.expected.json",
        EXPECTED_ROOT / "profile.expected.json",
        EXPECTED_ROOT / "projects.expected.json",
        EXPECTED_ROOT / "experience.expected.json",
    ]
    for item in required:
        assert item.exists()
        json.loads(item.read_text(encoding="utf-8"))


def test_regression_jd_no_salary_stays_null() -> None:
    source = (FIXTURES_ROOT / "sample_jd_without_salary.md").read_text(encoding="utf-8")
    parsed = parse_jd_text(source)
    assert parsed.salary_range is None


def test_regression_profile_without_certifications_stays_empty() -> None:
    source = (FIXTURES_ROOT / "sample_profile_without_certifications.md").read_text(
        encoding="utf-8"
    )
    parsed = parse_profile_text(source)
    assert parsed.certifications == []


def test_regression_projects_preserve_github_links_verbatim() -> None:
    source = (FIXTURES_ROOT / "sample_projects.md").read_text(encoding="utf-8")
    expected = json.loads((EXPECTED_ROOT / "projects.expected.json").read_text(encoding="utf-8"))

    parsed = parse_projects_text(source)
    assert [item.github_url for item in parsed] == expected["github_urls"]


def test_regression_experience_preserves_date_strings_exactly() -> None:
    source = (FIXTURES_ROOT / "sample_experience.md").read_text(encoding="utf-8")
    expected = json.loads((EXPECTED_ROOT / "experience.expected.json").read_text(encoding="utf-8"))

    parsed = parse_experience_text(source)
    assert [item.dates for item in parsed] == [role["dates"] for role in expected["roles"]]
