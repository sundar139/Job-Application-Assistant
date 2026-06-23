import json
from pathlib import Path

from app.models.experience import ExperienceRoleExtraction
from app.models.jd import JDExtraction
from app.models.profile import ProfileExtraction
from app.models.project import ProjectExtraction
from app.services.scoring.fit_scorer import generate_fit_report

FIT_FIXTURES = Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures" / "fit"


def _load_jd(name: str) -> JDExtraction:
    payload = json.loads((FIT_FIXTURES / name).read_text(encoding="utf-8"))
    return JDExtraction.model_validate(payload)


def _load_profile() -> ProfileExtraction:
    return ProfileExtraction.model_validate(
        json.loads((FIT_FIXTURES / "high_fit_profile.json").read_text(encoding="utf-8"))
    )


def _load_projects() -> list[ProjectExtraction]:
    payload = json.loads((FIT_FIXTURES / "high_fit_projects.json").read_text(encoding="utf-8"))
    return [ProjectExtraction.model_validate(item) for item in payload]


def _load_experience() -> list[ExperienceRoleExtraction]:
    payload = json.loads((FIT_FIXTURES / "high_fit_experience.json").read_text(encoding="utf-8"))
    return [ExperienceRoleExtraction.model_validate(item) for item in payload]


def test_high_fit_fixture_scores_good_or_strong() -> None:
    report = generate_fit_report(
        job_description=_load_jd("high_fit_jd.json"),
        profile=_load_profile(),
        projects=_load_projects(),
        experience=_load_experience(),
    )
    assert report.overall_score >= 75.0


def test_low_fit_fixture_blocks_generation() -> None:
    report = generate_fit_report(
        job_description=_load_jd("low_fit_jd.json"),
        profile=_load_profile(),
        projects=_load_projects(),
        experience=_load_experience(),
    )
    assert report.overall_score < 60.0
    assert report.resume_generation_allowed is False
    assert report.cover_letter_generation_allowed is False


def test_borderline_fit_fixture_scores_between_60_and_74() -> None:
    report = generate_fit_report(
        job_description=_load_jd("borderline_fit_jd.json"),
        profile=_load_profile(),
        projects=_load_projects(),
        experience=_load_experience(),
    )
    assert 60.0 <= report.overall_score < 75.0


def test_dimension_weights_and_weighted_sum_are_consistent() -> None:
    report = generate_fit_report(
        job_description=_load_jd("high_fit_jd.json"),
        profile=_load_profile(),
        projects=_load_projects(),
        experience=_load_experience(),
    )

    assert round(sum(item.weight for item in report.dimension_scores), 2) == 100.0
    assert (
        abs(sum(item.weighted_score for item in report.dimension_scores) - report.overall_score)
        <= 0.2
    )


def test_missing_required_skill_appears_in_critical_gaps() -> None:
    report = generate_fit_report(
        job_description=_load_jd("low_fit_jd.json"),
        profile=_load_profile(),
        projects=_load_projects(),
        experience=_load_experience(),
    )
    assert "Rust" in report.critical_gaps


def test_top_project_candidates_are_exactly_four_when_allowed() -> None:
    report = generate_fit_report(
        job_description=_load_jd("high_fit_jd.json"),
        profile=_load_profile(),
        projects=_load_projects(),
        experience=_load_experience(),
    )
    assert len(report.top_project_candidates) == 4
    assert all(
        item.github_url is None or item.github_url.startswith("https://github.com/")
        for item in report.top_project_candidates
    )


def test_repeated_scoring_is_deterministic() -> None:
    first = generate_fit_report(
        job_description=_load_jd("high_fit_jd.json"),
        profile=_load_profile(),
        projects=_load_projects(),
        experience=_load_experience(),
    )
    second = generate_fit_report(
        job_description=_load_jd("high_fit_jd.json"),
        profile=_load_profile(),
        projects=_load_projects(),
        experience=_load_experience(),
    )

    assert first.overall_score == second.overall_score
    assert [item.project_name for item in first.project_relevance_scores] == [
        item.project_name for item in second.project_relevance_scores
    ]
