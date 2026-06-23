import json
from pathlib import Path

from app.models.experience import ExperienceRoleExtraction
from app.models.jd import JDExtraction
from app.models.profile import ProfileExtraction
from app.models.project import ProjectExtraction
from app.models.resume import ResumeGenerationRequest
from app.services.resume.resume_generator import generate_resume_content
from app.services.resume.resume_validator import validate_resume_content

FIT_FIXTURES = Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures" / "fit"


def _load_json(name: str):
    return json.loads((FIT_FIXTURES / name).read_text(encoding="utf-8"))


def _sources() -> tuple[
    JDExtraction, ProfileExtraction, list[ProjectExtraction], list[ExperienceRoleExtraction]
]:
    jd = JDExtraction.model_validate(_load_json("high_fit_jd.json"))
    profile = ProfileExtraction.model_validate(_load_json("high_fit_profile.json"))
    projects = [
        ProjectExtraction.model_validate(item) for item in _load_json("high_fit_projects.json")
    ]
    experience = [
        ExperienceRoleExtraction.model_validate(item)
        for item in _load_json("high_fit_experience.json")
    ]
    return jd, profile, projects, experience


def _resume_content():
    jd, profile, projects, experience = _sources()
    from app.services.scoring.fit_scorer import score_fit_report

    fit_report = score_fit_report(
        jd=jd,
        profile=profile,
        projects=projects,
        experience=experience,
    )
    response = generate_resume_content(
        ResumeGenerationRequest(
            fit_report=fit_report,
            job_description=jd,
            profile=profile,
            projects=projects,
            experience=experience,
        )
    )
    assert response.resume_content is not None
    return response.resume_content, profile, projects, experience


def test_valid_resume_passes_content_checks() -> None:
    content, profile, projects, experience = _resume_content()
    result = validate_resume_content(
        content,
        profile=profile,
        projects=projects,
        experience=experience,
    )
    assert result.is_valid is True


def test_wrong_project_count_fails() -> None:
    content, profile, projects, experience = _resume_content()
    content.projects.append(content.projects[0])
    result = validate_resume_content(
        content, profile=profile, projects=projects, experience=experience
    )
    check = next(item for item in result.checks if item.check_id == "exactly_4_projects")
    assert check.status == "fail"


def test_fake_github_link_fails() -> None:
    content, profile, projects, experience = _resume_content()
    content.projects[0].github_url = "https://github.com/fake-org/fake-repo"
    result = validate_resume_content(
        content, profile=profile, projects=projects, experience=experience
    )
    check = next(item for item in result.checks if item.check_id == "no_fake_github_links")
    assert check.status == "fail"


def test_unsupported_skill_fails() -> None:
    content, profile, projects, experience = _resume_content()
    content.skills.categories["Programming & Tools"].append("Kubernetes")
    result = validate_resume_content(
        content, profile=profile, projects=projects, experience=experience
    )
    check = next(item for item in result.checks if item.check_id == "no_unsupported_tools")
    assert check.status == "fail"


def test_unsupported_employer_and_date_fail() -> None:
    content, profile, projects, experience = _resume_content()
    content.experience[0].company = "FakeCorp"
    content.experience[0].dates = "2030-2031"
    result = validate_resume_content(
        content, profile=profile, projects=projects, experience=experience
    )
    employer_check = next(
        item for item in result.checks if item.check_id == "no_unsupported_employers"
    )
    date_check = next(item for item in result.checks if item.check_id == "no_unsupported_dates")
    assert employer_check.status == "fail"
    assert date_check.status == "fail"


def test_deferred_checks_present() -> None:
    content, profile, projects, experience = _resume_content()
    result = validate_resume_content(
        content, profile=profile, projects=projects, experience=experience
    )
    compile_check = next(
        item for item in result.checks if item.check_id == "resume_compile_success_deferred"
    )
    page_check = next(item for item in result.checks if item.check_id == "resume_one_page_deferred")
    assert compile_check.status == "deferred_until_rendering"
    assert page_check.status == "deferred_until_rendering"


def test_validation_warnings_are_exposed() -> None:
    content, profile, projects, experience = _resume_content()
    content.projects[0].github_url = "https://github.com/fake-org/fake-repo"
    result = validate_resume_content(
        content, profile=profile, projects=projects, experience=experience
    )
    assert result.warnings
