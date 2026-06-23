import json
from datetime import UTC, datetime
from pathlib import Path

from app.models.cover_letter import (
    CoverLetterContent,
    CoverLetterRecipient,
    CoverLetterValidationResult,
)
from app.models.experience import ExperienceRoleExtraction
from app.models.jd import JDExtraction
from app.models.profile import ProfileExtraction
from app.models.project import ProjectExtraction
from app.models.resume import ResumeContent
from app.services.cover_letter.cover_letter_validator import validate_cover_letter_against_sources

RESUME_FIXTURES = Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures" / "resume"


def _load_json(name: str):
    return json.loads((RESUME_FIXTURES / name).read_text(encoding="utf-8"))


def _sources() -> tuple[
    JDExtraction,
    ResumeContent,
    ProfileExtraction,
    list[ProjectExtraction],
    list[ExperienceRoleExtraction],
]:
    raw_resume = _load_json("sample_resume_with_fake_github.json")
    raw_resume["projects"][0]["github_url"] = "https://github.com/example/claims-triage-copilot"

    payload = _load_json("sample_resume_sources.json")
    return (
        JDExtraction.model_validate(payload["job_description"]),
        ResumeContent.model_validate(raw_resume),
        ProfileExtraction.model_validate(payload["profile"]),
        [ProjectExtraction.model_validate(item) for item in payload["projects"]],
        [ExperienceRoleExtraction.model_validate(item) for item in payload["experience"]],
    )


def _content() -> CoverLetterContent:
    return CoverLetterContent(
        date="2026-06-23",
        recipient=CoverLetterRecipient(
            hiring_manager_name="Hiring Manager",
            company_name="Pond & Company",
            company_address=None,
            role_title="AI Engineer",
        ),
        opening_paragraph="I am applying for the AI Engineer role at Pond & Company.",
        project_alignment_paragraph=(
            "I delivered outcomes in Claims Triage Copilot and Contract Intelligence Assistant."
        ),
        experience_alignment_paragraph=(
            "I delivered 32% and 22% improvements across research and production work."
        ),
        closing_paragraph="I welcome an interview to discuss fit.",
        selected_project_names=[
            "Claims Triage Copilot",
            "Contract Intelligence Assistant",
            "Incident Narrative Analyzer",
            "Interview Prep Knowledge Graph",
        ],
        evidence_sources=[],
        validation_result=CoverLetterValidationResult(is_valid=True),
        generated_at=datetime.now(UTC),
    )


def test_fake_project_is_flagged() -> None:
    jd, resume_content, profile, projects, experience = _sources()
    content = _content()
    content.selected_project_names[0] = "Fake Project"
    result = validate_cover_letter_against_sources(
        content,
        job_description=jd,
        resume_content=resume_content,
        profile=profile,
        projects=projects,
        experience=experience,
    )
    assert any(
        item.check_id == "no_fake_project_references" and item.status == "fail"
        for item in result.checks
    )


def test_unsupported_metric_is_flagged() -> None:
    jd, resume_content, profile, projects, experience = _sources()
    content = _content()
    content.experience_alignment_paragraph = "I produced 99% improvement in all systems."
    result = validate_cover_letter_against_sources(
        content,
        job_description=jd,
        resume_content=resume_content,
        profile=profile,
        projects=projects,
        experience=experience,
    )
    assert any(
        item.check_id == "no_unsupported_metrics" and item.status == "fail"
        for item in result.checks
    )


def test_company_and_role_mismatch_are_flagged() -> None:
    jd, resume_content, profile, projects, experience = _sources()
    content = _content()
    content.recipient.company_name = "Other Company"
    content.recipient.role_title = "Principal Engineer"
    result = validate_cover_letter_against_sources(
        content,
        job_description=jd,
        resume_content=resume_content,
        profile=profile,
        projects=projects,
        experience=experience,
    )
    assert any(
        item.check_id == "company_matches_jd" and item.status == "fail"
        for item in result.checks
    )
    assert any(
        item.check_id == "role_title_matches_jd" and item.status == "fail"
        for item in result.checks
    )
