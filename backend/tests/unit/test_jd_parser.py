import json
from pathlib import Path

from app.models.jd import JDExtraction
from app.services.extraction.jd_parser import parse_jd_text

FIXTURES_ROOT = Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures"


def test_jd_parser_extracts_required_fields() -> None:
    source = (FIXTURES_ROOT / "sample_pond_company_jd.md").read_text(encoding="utf-8")
    expected = json.loads(
        (FIXTURES_ROOT / "expected" / "jd_pond_company.expected.json").read_text(encoding="utf-8")
    )

    parsed = parse_jd_text(source)

    assert parsed.company_name == expected["company_name"]
    assert parsed.job_title == expected["job_title"]
    assert "Georgia" in (parsed.location or "")
    assert "Python" in parsed.required_skills
    assert "AI Engineer" in parsed.ats_keywords
    assert "RAG" in parsed.ats_keywords
    assert parsed.evidence


def test_jd_without_salary_returns_null_salary() -> None:
    source = (FIXTURES_ROOT / "sample_jd_without_salary.md").read_text(encoding="utf-8")
    parsed = parse_jd_text(source)

    assert parsed.salary_range is None


def test_jd_output_validates_with_pydantic_model() -> None:
    source = (FIXTURES_ROOT / "sample_pond_company_jd.md").read_text(encoding="utf-8")
    parsed = parse_jd_text(source)

    validated = JDExtraction.model_validate(parsed.model_dump())
    assert validated.company_name == "Pond & Company"
