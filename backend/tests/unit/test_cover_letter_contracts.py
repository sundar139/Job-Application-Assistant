import json
from datetime import UTC, datetime
from pathlib import Path

import pytest

from app.models.cover_letter import (
    CoverLetterContent,
    CoverLetterRecipient,
    CoverLetterValidationCheck,
    CoverLetterValidationResult,
)
from app.models.experience import ExperienceRoleExtraction
from app.models.jd import JDExtraction
from app.models.profile import ProfileExtraction
from app.models.project import ProjectExtraction
from app.models.resume import ResumeContent
from app.services.cover_letter.cover_letter_validator import validate_cover_letter_against_sources
from app.validators.cover_letter_validation import export_cover_letter_schemas

RESUME_FIXTURES = Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures" / "resume"


def _load_json(name: str):
    return json.loads((RESUME_FIXTURES / name).read_text(encoding="utf-8"))


def _valid_content() -> CoverLetterContent:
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
            "I led delivery for Claims Triage Copilot and Contract Intelligence Assistant."
        ),
        experience_alignment_paragraph=(
            "As Senior Machine Learning Engineer and Research Assistant, "
            "I delivered 32% and 22% improvements."
        ),
        closing_paragraph="I welcome the opportunity to discuss next steps.",
        selected_project_names=[
            "Claims Triage Copilot",
            "Contract Intelligence Assistant",
            "Incident Narrative Analyzer",
            "Interview Prep Knowledge Graph",
        ],
        evidence_sources=[],
        validation_result=CoverLetterValidationResult(
            is_valid=True,
            checks=[
                CoverLetterValidationCheck(
                    check_id="seed",
                    status="pass",
                    risk_level="low",
                    message="seed",
                )
            ],
        ),
        generated_at=datetime.now(UTC),
    )


def _source_bundle() -> tuple[
    JDExtraction,
    ResumeContent,
    ProfileExtraction,
    list[ProjectExtraction],
    list[ExperienceRoleExtraction],
]:
    payload = _load_json("sample_resume_sources.json")
    return (
        JDExtraction.model_validate(payload["job_description"]),
        ResumeContent.model_validate(_load_json("sample_resume_with_fake_github.json")).model_copy(
            update={
                "projects": [
                    item
                    for item in ResumeContent.model_validate(
                        _load_json("sample_resume_with_fake_github.json")
                    ).projects
                    if item.name != "Claims Triage Copilot"
                ]
            }
        ),
        ProfileExtraction.model_validate(payload["profile"]),
        [ProjectExtraction.model_validate(item) for item in payload["projects"]],
        [ExperienceRoleExtraction.model_validate(item) for item in payload["experience"]],
    )


def _resume_content_for_validation() -> ResumeContent:
    # Use source-valid resume fixture by patching fake github back to source URL.
    raw = _load_json("sample_resume_with_fake_github.json")
    raw["projects"][0]["github_url"] = "https://github.com/example/claims-triage-copilot"
    return ResumeContent.model_validate(raw)


def test_valid_cover_letter_passes() -> None:
    content = _valid_content()
    payload = _load_json("sample_resume_sources.json")
    result = validate_cover_letter_against_sources(
        content,
        job_description=JDExtraction.model_validate(payload["job_description"]),
        resume_content=_resume_content_for_validation(),
        profile=ProfileExtraction.model_validate(payload["profile"]),
        projects=[ProjectExtraction.model_validate(item) for item in payload["projects"]],
        experience=[
            ExperienceRoleExtraction.model_validate(item)
            for item in payload["experience"]
        ],
    )
    assert result.is_valid is True


@pytest.mark.parametrize(
    "project_count",
    [3, 5],
)
def test_invalid_project_count_fails(project_count: int) -> None:
    content = _valid_content()
    if project_count == 3:
        content.selected_project_names = content.selected_project_names[:3]
    else:
        content.selected_project_names.append("Treasury Forecast Workbench")

    with pytest.raises(ValueError):
        CoverLetterContent.model_validate(content.model_dump())


def test_fake_project_reference_fails() -> None:
    content = _valid_content()
    content.selected_project_names[0] = "Fake Project"
    payload = _load_json("sample_resume_sources.json")
    result = validate_cover_letter_against_sources(
        content,
        job_description=JDExtraction.model_validate(payload["job_description"]),
        resume_content=_resume_content_for_validation(),
        profile=ProfileExtraction.model_validate(payload["profile"]),
        projects=[ProjectExtraction.model_validate(item) for item in payload["projects"]],
        experience=[
            ExperienceRoleExtraction.model_validate(item)
            for item in payload["experience"]
        ],
    )
    check = next(item for item in result.checks if item.check_id == "no_fake_project_references")
    assert check.status == "fail"


def test_mismatched_company_fails() -> None:
    content = _valid_content()
    content.recipient.company_name = "Other Company"
    payload = _load_json("sample_resume_sources.json")
    result = validate_cover_letter_against_sources(
        content,
        job_description=JDExtraction.model_validate(payload["job_description"]),
        resume_content=_resume_content_for_validation(),
        profile=ProfileExtraction.model_validate(payload["profile"]),
        projects=[ProjectExtraction.model_validate(item) for item in payload["projects"]],
        experience=[
            ExperienceRoleExtraction.model_validate(item)
            for item in payload["experience"]
        ],
    )
    check = next(item for item in result.checks if item.check_id == "company_matches_jd")
    assert check.status == "fail"


def test_mismatched_job_title_fails() -> None:
    content = _valid_content()
    content.recipient.role_title = "Platform Engineer"
    payload = _load_json("sample_resume_sources.json")
    result = validate_cover_letter_against_sources(
        content,
        job_description=JDExtraction.model_validate(payload["job_description"]),
        resume_content=_resume_content_for_validation(),
        profile=ProfileExtraction.model_validate(payload["profile"]),
        projects=[ProjectExtraction.model_validate(item) for item in payload["projects"]],
        experience=[
            ExperienceRoleExtraction.model_validate(item)
            for item in payload["experience"]
        ],
    )
    check = next(item for item in result.checks if item.check_id == "role_title_matches_jd")
    assert check.status == "fail"


def test_fake_metric_fails() -> None:
    content = _valid_content()
    content.experience_alignment_paragraph = "I delivered 99% improvement in all pipelines."
    payload = _load_json("sample_resume_sources.json")
    result = validate_cover_letter_against_sources(
        content,
        job_description=JDExtraction.model_validate(payload["job_description"]),
        resume_content=_resume_content_for_validation(),
        profile=ProfileExtraction.model_validate(payload["profile"]),
        projects=[ProjectExtraction.model_validate(item) for item in payload["projects"]],
        experience=[
            ExperienceRoleExtraction.model_validate(item)
            for item in payload["experience"]
        ],
    )
    check = next(item for item in result.checks if item.check_id == "no_unsupported_metrics")
    assert check.status == "fail"


def test_schema_files_are_valid_json(tmp_path: Path) -> None:
    export_map = export_cover_letter_schemas()
    for path in export_map.values():
        loaded = json.loads(path.read_text(encoding="utf-8"))
        assert isinstance(loaded, dict)
