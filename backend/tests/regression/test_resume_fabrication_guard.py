import json
from pathlib import Path

from app.models.experience import ExperienceRoleExtraction
from app.models.fit import FitReport
from app.models.jd import JDExtraction
from app.models.profile import ProfileExtraction
from app.models.project import ProjectExtraction
from app.models.resume import ResumeContent, ResumeGenerationRequest
from app.services.resume.resume_generator import generate_resume_content
from app.services.resume.resume_validator import validate_resume_content

RESUME_FIXTURES = Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures" / "resume"


def _load_json(name: str):
    return json.loads((RESUME_FIXTURES / name).read_text(encoding="utf-8"))


def _sources() -> tuple[
    ProfileExtraction,
    list[ProjectExtraction],
    list[ExperienceRoleExtraction],
]:
    payload = _load_json("sample_resume_sources.json")
    return (
        ProfileExtraction.model_validate(payload["profile"]),
        [ProjectExtraction.model_validate(item) for item in payload["projects"]],
        [ExperienceRoleExtraction.model_validate(item) for item in payload["experience"]],
    )


def _valid_resume() -> ResumeContent:
    payload = _load_json("sample_resume_sources.json")
    response = generate_resume_content(
        ResumeGenerationRequest(
            fit_report=FitReport.model_validate(_load_json("sample_allowed_fit_report.json")),
            job_description=JDExtraction.model_validate(payload["job_description"]),
            profile=ProfileExtraction.model_validate(payload["profile"]),
            projects=[ProjectExtraction.model_validate(item) for item in payload["projects"]],
            experience=[
                ExperienceRoleExtraction.model_validate(item)
                for item in payload["experience"]
            ],
        )
    )
    assert response.resume_content is not None
    return response.resume_content


def _check_status(result, check_id: str) -> str:
    return next(item.status for item in result.checks if item.check_id == check_id)


def test_unsupported_skill_is_flagged() -> None:
    profile, projects, experience = _sources()
    content = ResumeContent.model_validate(_load_json("sample_resume_with_unsupported_skill.json"))
    result = validate_resume_content(
        content,
        profile=profile,
        projects=projects,
        experience=experience,
    )
    assert _check_status(result, "no_unsupported_tools") == "fail"
    assert any(
        warning.message == "Unsupported tool or skill detected." for warning in result.warnings
    )


def test_unsupported_employer_title_and_date_are_flagged() -> None:
    profile, projects, experience = _sources()
    content = _valid_resume()
    content.experience[0].company = "Fabricated Employer"
    content.experience[0].title = "Fabricated Title"
    content.experience[0].dates = "2032 - 2034"

    result = validate_resume_content(
        content,
        profile=profile,
        projects=projects,
        experience=experience,
    )

    assert _check_status(result, "no_unsupported_employers") == "fail"
    assert _check_status(result, "no_unsupported_titles") == "fail"
    assert _check_status(result, "no_unsupported_dates") == "fail"


def test_unsupported_metric_is_flagged() -> None:
    profile, projects, experience = _sources()
    content = _valid_resume()
    content.experience[0].bullets[0] = (
        "Lead fabricated impact program using Python, achieving 99% fabricated lift."
    )

    result = validate_resume_content(
        content,
        profile=profile,
        projects=projects,
        experience=experience,
    )

    assert _check_status(result, "no_unsupported_tools") == "fail"
    assert any(warning.message == "Unsupported metric detected." for warning in result.warnings)
