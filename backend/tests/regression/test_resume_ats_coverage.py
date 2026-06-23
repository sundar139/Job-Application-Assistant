import json
from pathlib import Path

from app.models.experience import ExperienceRoleExtraction
from app.models.fit import FitReport
from app.models.jd import JDExtraction
from app.models.profile import ProfileExtraction
from app.models.project import ProjectExtraction
from app.models.resume import ResumeGenerationRequest
from app.services.resume.resume_generator import generate_resume_content
from app.services.resume.resume_validator import validate_resume_content

RESUME_FIXTURES = Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures" / "resume"


def _load_json(name: str):
    return json.loads((RESUME_FIXTURES / name).read_text(encoding="utf-8"))


def _resume_and_sources():
    payload = _load_json("sample_resume_sources.json")
    jd = JDExtraction.model_validate(payload["job_description"])
    profile = ProfileExtraction.model_validate(payload["profile"])
    projects = [ProjectExtraction.model_validate(item) for item in payload["projects"]]
    experience = [
        ExperienceRoleExtraction.model_validate(item) for item in payload["experience"]
    ]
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
    return response.resume_content, jd, profile, projects, experience


def test_ats_coverage_meets_threshold_for_supported_required_skills() -> None:
    content, _, _, _, _ = _resume_and_sources()
    assert content.ats_report.required_keyword_coverage_percent >= 80.0


def test_no_skill_or_tool_is_inserted_without_source_support() -> None:
    content, _, profile, projects, experience = _resume_and_sources()
    result = validate_resume_content(
        content,
        profile=profile,
        projects=projects,
        experience=experience,
    )
    check = next(item for item in result.checks if item.check_id == "no_unsupported_tools")
    assert check.status == "pass"


def test_renderer_dependent_checks_are_deferred() -> None:
    content, _, profile, projects, experience = _resume_and_sources()
    result = validate_resume_content(
        content,
        profile=profile,
        projects=projects,
        experience=experience,
    )
    deferred = {
        item.check_id: item.status
        for item in result.checks
        if item.check_id in {"resume_compile_success_deferred", "resume_one_page_deferred"}
    }
    assert deferred["resume_compile_success_deferred"] == "deferred_until_rendering"
    assert deferred["resume_one_page_deferred"] == "deferred_until_rendering"
