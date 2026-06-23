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
    JDExtraction,
    ProfileExtraction,
    list[ProjectExtraction],
    list[ExperienceRoleExtraction],
]:
    payload = _load_json("sample_resume_sources.json")
    return (
        JDExtraction.model_validate(payload["job_description"]),
        ProfileExtraction.model_validate(payload["profile"]),
        [ProjectExtraction.model_validate(item) for item in payload["projects"]],
        [ExperienceRoleExtraction.model_validate(item) for item in payload["experience"]],
    )


def test_github_links_are_copied_verbatim_from_sources() -> None:
    jd, profile, projects, experience = _sources()
    response = generate_resume_content(
        ResumeGenerationRequest(
            fit_report=FitReport.model_validate(_load_json("sample_allowed_fit_report.json")),
            job_description=jd,
            profile=profile,
            projects=projects,
            experience=experience,
        )
    )
    assert response.resume_content is not None

    source_links = {item.github_url for item in projects if item.github_url}
    generated_links = {
        item.github_url for item in response.resume_content.projects if item.github_url
    }
    assert generated_links
    assert generated_links.issubset(source_links)


def test_fake_github_link_is_flagged() -> None:
    _, profile, projects, experience = _sources()
    content = ResumeContent.model_validate(_load_json("sample_resume_with_fake_github.json"))
    result = validate_resume_content(
        content,
        profile=profile,
        projects=projects,
        experience=experience,
    )

    check = next(item for item in result.checks if item.check_id == "no_fake_github_links")
    assert check.status == "fail"
    assert any(warning.claim and "fake-org" in warning.claim for warning in result.warnings)
