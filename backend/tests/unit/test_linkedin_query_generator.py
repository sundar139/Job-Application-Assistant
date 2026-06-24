from app.models.networking import LinkedinQuery
from app.services.networking.linkedin_query_generator import generate_linkedin_queries
from app.validators.networking_validation import validate_linkedin_queries


def _queries(**overrides) -> list[LinkedinQuery]:
    defaults = dict(
        company_name="Pond & Company",
        job_title="AI Engineer",
        role_keywords=["Machine Learning Engineer"],
        has_ksu_education=False,
    )
    defaults.update(overrides)
    return generate_linkedin_queries(**defaults)


def test_queries_are_strings() -> None:
    for item in _queries():
        assert isinstance(item.query, str)
        assert item.query.strip()


def test_queries_contain_site_marker() -> None:
    for item in _queries():
        assert "site:linkedin.com/in" in item.query


def test_queries_have_no_forbidden_tokens() -> None:
    assert validate_linkedin_queries(_queries()) == []


def test_alumni_query_appears_with_ksu_evidence() -> None:
    with_ksu = _queries(has_ksu_education=True)
    assert any(item.category == "alumni" for item in with_ksu)


def test_alumni_query_absent_without_ksu_evidence() -> None:
    without_ksu = _queries(has_ksu_education=False)
    assert not any(item.category == "alumni" for item in without_ksu)


def test_company_and_title_appear_in_queries() -> None:
    queries = _queries()
    blob = " ".join(item.query for item in queries)
    assert "Pond & Company" in blob
    assert "AI Engineer" in blob
