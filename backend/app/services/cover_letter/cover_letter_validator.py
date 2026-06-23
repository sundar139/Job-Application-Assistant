import re

from app.models.cover_letter import (
    CoverLetterContent,
    CoverLetterValidationCheck,
    CoverLetterValidationResult,
)
from app.models.experience import ExperienceRoleExtraction
from app.models.jd import JDExtraction
from app.models.profile import ProfileExtraction
from app.models.project import ProjectExtraction
from app.models.resume import ResumeContent


def _check(
    check_id: str,
    passed: bool,
    message: str,
    risk: str = "medium",
) -> CoverLetterValidationCheck:
    return CoverLetterValidationCheck(
        check_id=check_id,
        status="pass" if passed else "fail",
        risk_level="low" if passed else risk,
        message=message,
    )


def _extract_metric_tokens(text: str) -> set[str]:
    return {match.lower() for match in re.findall(r"\d+(?:\.\d+)?%", text)}


def validate_cover_letter_against_sources(
    content: CoverLetterContent,
    *,
    job_description: JDExtraction,
    resume_content: ResumeContent,
    profile: ProfileExtraction,
    projects: list[ProjectExtraction],
    experience: list[ExperienceRoleExtraction],
) -> CoverLetterValidationResult:
    checks: list[CoverLetterValidationCheck] = []

    resume_project_names = [item.name for item in resume_content.projects]
    resume_project_set = {item.lower() for item in resume_project_names}
    selected_set = {item.lower() for item in content.selected_project_names}

    checks.append(
        _check(
            "exact_project_count",
            len(content.selected_project_names) == 4,
            "Cover letter must reference exactly 4 selected projects.",
            "high",
        )
    )

    checks.append(
        _check(
            "projects_match_resume_selection",
            selected_set == resume_project_set,
            "Cover letter projects must exactly match resume selected projects.",
            "high",
        )
    )

    checks.append(
        _check(
            "company_matches_jd",
            content.recipient.company_name.strip().lower()
            == (job_description.company_name or "").strip().lower(),
            "Company name must match structured JD.",
            "high",
        )
    )

    checks.append(
        _check(
            "role_title_matches_jd",
            content.recipient.role_title.strip().lower()
            == (job_description.job_title or "").strip().lower(),
            "Role title must match structured JD.",
            "high",
        )
    )

    source_project_names = {item.name.lower() for item in projects}
    checks.append(
        _check(
            "no_fake_project_references",
            all(item.lower() in source_project_names for item in content.selected_project_names),
            "Cover letter project references must be source-supported.",
            "high",
        )
    )

    supported_metrics: set[str] = set()
    for metric in profile.metrics:
        supported_metrics.update(_extract_metric_tokens(metric))
    for project in projects:
        for metric in project.metrics:
            supported_metrics.update(_extract_metric_tokens(metric))
    for role in experience:
        for metric in role.metrics:
            supported_metrics.update(_extract_metric_tokens(metric))

    body_text = " ".join(
        [
            content.opening_paragraph,
            content.project_alignment_paragraph,
            content.experience_alignment_paragraph,
            content.closing_paragraph,
        ]
    )
    observed_metrics = _extract_metric_tokens(body_text)
    checks.append(
        _check(
            "no_unsupported_metrics",
            observed_metrics.issubset(supported_metrics),
            "Cover letter metrics must be source-supported.",
            "high",
        )
    )

    if content.recipient.company_address:
        location = (job_description.location or "").strip().lower()
        address = content.recipient.company_address.strip().lower()
        address_supported = bool(location) and location in address
    else:
        address_supported = True
    checks.append(
        _check(
            "no_unsupported_company_detail",
            address_supported,
            "Company address must be source-supported when provided.",
            "medium",
        )
    )

    checks.append(
        _check(
            "paragraphs_non_empty",
            all(
                item.strip()
                for item in (
                    content.opening_paragraph,
                    content.project_alignment_paragraph,
                    content.experience_alignment_paragraph,
                    content.closing_paragraph,
                )
            ),
            "Cover letter paragraphs must be non-empty.",
            "high",
        )
    )

    is_valid = all(item.status == "pass" for item in checks)
    return CoverLetterValidationResult(is_valid=is_valid, checks=checks)
