from datetime import UTC, datetime

from app.models.cover_letter import (
    CoverLetterContent,
    CoverLetterGenerationRequest,
    CoverLetterGenerationResponse,
    CoverLetterRecipient,
    CoverLetterValidationResult,
)
from app.models.resume import ResumeEvidenceSource
from app.services.cover_letter.cover_letter_validator import validate_cover_letter_against_sources


def _collect_metrics(request: CoverLetterGenerationRequest) -> list[str]:
    values: list[str] = []
    values.extend(request.profile.metrics)
    for project in request.projects:
        values.extend(project.metrics)
    for role in request.experience:
        values.extend(role.metrics)

    deduped: list[str] = []
    seen: set[str] = set()
    for item in values:
        key = item.strip().lower()
        if key and key not in seen:
            seen.add(key)
            deduped.append(item.strip())
    return deduped


def generate_cover_letter_content(
    request: CoverLetterGenerationRequest,
) -> CoverLetterGenerationResponse:
    fit = request.fit_report
    if fit.overall_score < 60.0 or not fit.cover_letter_generation_allowed:
        return CoverLetterGenerationResponse(
            blocked=True,
            reason=(
                "Cover letter generation is blocked because fit score is below 60 "
                "or cover letter generation is not allowed."
            ),
            cover_letter_content=None,
            validation_result=CoverLetterValidationResult(is_valid=False),
        )

    selected_projects = [item.name for item in request.resume_content.projects]
    project_lookup = {item.name.lower(): item for item in request.projects}
    selected_project_objects = [
        project_lookup[name.lower()]
        for name in selected_projects
        if name.lower() in project_lookup
    ]

    headline_projects = ", ".join(selected_projects[:2])
    supported_metrics = _collect_metrics(request)
    headline_metric = supported_metrics[0] if supported_metrics else "measurable outcomes"
    primary_stack = "Python and FastAPI"
    if selected_project_objects:
        primary_stack = ", ".join(selected_project_objects[0].tech_stack[:2])

    opening = (
        f"I am applying for the {request.job_description.job_title} role at "
        f"{request.job_description.company_name}, where I can deliver reliable "
        "agentic AI solutions grounded in production evidence."
    )

    project_alignment = (
        f"Across {headline_projects}, I delivered source-backed outcomes using "
        f"{primary_stack} "
        f"with documented impact including {headline_metric}."
    )

    role_names = [role.title for role in request.experience]
    experience_alignment = (
        f"My experience as {' and '.join(role_names[:2])} demonstrates consistent "
        "delivery across stakeholder collaboration, system reliability, and "
        "clear communication for high-priority launches."
    )

    closing = (
        "I would welcome the opportunity to discuss how this background can "
        "support your team and contribute immediately in the role."
    )

    content = CoverLetterContent(
        date=datetime.now(UTC).date().isoformat(),
        recipient=CoverLetterRecipient(
            hiring_manager_name=None,
            company_name=request.job_description.company_name or "Unknown Company",
            company_address=None,
            role_title=request.job_description.job_title or "Unknown Role",
        ),
        opening_paragraph=opening,
        project_alignment_paragraph=project_alignment,
        experience_alignment_paragraph=experience_alignment,
        closing_paragraph=closing,
        selected_project_names=selected_projects,
        evidence_sources=[
            ResumeEvidenceSource(
                source_kind="resume",
                field_name="selected_project_names",
                source_value=name,
            )
            for name in selected_projects
        ],
        validation_result=CoverLetterValidationResult(is_valid=True),
        fit_report_id=request.fit_report.id,
        resume_content_id=None,
        chat_id=request.chat_id,
        generated_at=datetime.now(UTC),
    )

    validation_result = validate_cover_letter_against_sources(
        content,
        job_description=request.job_description,
        resume_content=request.resume_content,
        profile=request.profile,
        projects=request.projects,
        experience=request.experience,
    )
    validated_content = content.model_copy(update={"validation_result": validation_result})

    return CoverLetterGenerationResponse(
        blocked=False,
        reason=None,
        cover_letter_content=validated_content,
        validation_result=validation_result,
    )
