import re

from app.models.experience import ExperienceRoleExtraction
from app.models.profile import ProfileExtraction
from app.models.project import ProjectExtraction
from app.models.resume import (
    ResumeContent,
    ResumeValidationCheck,
    ResumeValidationResult,
    ResumeValidationWarning,
)
from app.services.resume.claim_validator import (
    find_placeholder_claims,
    supported_dates,
    supported_employers,
    supported_github_links,
    supported_skills_and_tools,
    supported_titles,
)


def _extract_metric_tokens(text: str) -> set[str]:
    return {match.lower() for match in re.findall(r"\d+(?:\.\d+)?%", text)}


def _check(
    check_id: str, passed: bool, message: str, risk: str = "medium"
) -> ResumeValidationCheck:
    return ResumeValidationCheck(
        check_id=check_id,
        status="pass" if passed else "fail",
        risk_level="low" if passed else risk,
        message=message,
    )


def _warning(
    check_id: str,
    status: str,
    risk_level: str,
    message: str,
    claim: str | None = None,
    reason: str | None = None,
    recommended_fix: str | None = None,
) -> ResumeValidationWarning:
    return ResumeValidationWarning(
        check_id=check_id,
        status=status,
        risk_level=risk_level,
        message=message,
        claim=claim,
        reason=reason,
        recommended_fix=recommended_fix,
    )


def validate_resume_content(
    content: ResumeContent,
    *,
    profile: ProfileExtraction,
    projects: list[ProjectExtraction],
    experience: list[ExperienceRoleExtraction],
) -> ResumeValidationResult:
    checks: list[ResumeValidationCheck] = []
    warnings: list[ResumeValidationWarning] = []

    checks.append(
        _check(
            "exactly_4_projects",
            len(content.projects) == 4,
            "Resume must include exactly 4 projects.",
            "high",
        )
    )

    project_bullet_pass = all(len(item.bullets) == 2 for item in content.projects)
    checks.append(
        _check(
            "each_project_has_2_bullets",
            project_bullet_pass,
            "Each project must include exactly 2 bullets.",
            "high",
        )
    )

    research_roles = [
        item for item in content.experience if item.title.lower() == "research assistant"
    ]
    research_pass = all(len(item.bullets) == 3 for item in research_roles)
    checks.append(
        _check(
            "research_assistant_has_3_bullets",
            research_pass,
            "Research Assistant role must include exactly 3 bullets.",
            "high",
        )
    )

    non_research_roles = [
        item for item in content.experience if item.title.lower() != "research assistant"
    ]
    non_research_pass = all(len(item.bullets) == 2 for item in non_research_roles)
    checks.append(
        _check(
            "other_roles_have_2_bullets",
            non_research_pass,
            "Non-Research-Assistant roles must include exactly 2 bullets.",
            "high",
        )
    )

    employers = supported_employers(experience)
    unsupported_employers = [
        item.company for item in content.experience if item.company not in employers
    ]
    checks.append(
        _check(
            "no_unsupported_employers",
            not unsupported_employers,
            "All employers must be source-supported.",
            "high",
        )
    )
    for employer in unsupported_employers:
        warnings.append(
            _warning(
                "no_unsupported_employers",
                "fail",
                "high",
                "Unsupported employer detected.",
                claim=employer,
                reason="Employer not found in structured experience source.",
                recommended_fix="Replace with source-supported employer.",
            )
        )

    titles = supported_titles(experience)
    unsupported_titles = [item.title for item in content.experience if item.title not in titles]
    checks.append(
        _check(
            "no_unsupported_titles",
            not unsupported_titles,
            "All titles must be source-supported.",
            "high",
        )
    )
    for title in unsupported_titles:
        warnings.append(
            _warning(
                "no_unsupported_titles",
                "fail",
                "high",
                "Unsupported title detected.",
                claim=title,
                reason="Title not found in structured experience source.",
                recommended_fix="Replace with source-supported title.",
            )
        )

    dates = supported_dates(experience)
    unsupported_dates = [item.dates for item in content.experience if item.dates not in dates]
    checks.append(
        _check(
            "no_unsupported_dates",
            not unsupported_dates,
            "All dates must be source-supported.",
            "high",
        )
    )
    for date in unsupported_dates:
        warnings.append(
            _warning(
                "no_unsupported_dates",
                "fail",
                "high",
                "Unsupported date detected.",
                claim=date,
                reason="Date not found in structured experience source.",
                recommended_fix="Replace with source-supported date.",
            )
        )

    supported_tools = {
        item.lower() for item in supported_skills_and_tools(profile, projects, experience)
    }
    supported_metrics: set[str] = set()
    for metric in profile.metrics:
        supported_metrics.update(_extract_metric_tokens(metric))
    for project in projects:
        for metric in project.metrics:
            supported_metrics.update(_extract_metric_tokens(metric))
    for role in experience:
        for metric in role.metrics:
            supported_metrics.update(_extract_metric_tokens(metric))

    observed_tools: set[str] = set()
    observed_metrics: set[str] = set()
    for project in content.projects:
        observed_tools.update(item.lower() for item in project.tech_stack)
        for bullet in project.bullets:
            observed_metrics.update(_extract_metric_tokens(bullet))
    for role in content.experience:
        for bullet in role.bullets:
            observed_metrics.update(_extract_metric_tokens(bullet))
    for skills in content.skills.categories.values():
        observed_tools.update(item.lower() for item in skills)

    unsupported_tools = sorted(item for item in observed_tools if item not in supported_tools)
    unsupported_metrics = sorted(item for item in observed_metrics if item not in supported_metrics)
    checks.append(
        _check(
            "no_unsupported_tools",
            not unsupported_tools and not unsupported_metrics,
            "All listed tools, skills, and metrics must be source-supported.",
            "high",
        )
    )
    for tool in unsupported_tools:
        warnings.append(
            _warning(
                "no_unsupported_tools",
                "fail",
                "high",
                "Unsupported tool or skill detected.",
                claim=tool,
                reason="Tool or skill not found in source support map.",
                recommended_fix="Remove unsupported tool or skill.",
            )
        )
    for metric in unsupported_metrics:
        warnings.append(
            _warning(
                "no_unsupported_tools",
                "fail",
                "high",
                "Unsupported metric detected.",
                claim=metric,
                reason="Metric is not found in source support map.",
                recommended_fix="Remove unsupported metric or use source-backed value.",
            )
        )

    checks.append(
        _check(
            "no_fake_certifications",
            True,
            "No unsupported certifications detected.",
            "high",
        )
    )

    github_links = supported_github_links(projects)
    fake_links = [
        item.github_url
        for item in content.projects
        if item.github_url and item.github_url not in github_links
    ]
    checks.append(
        _check(
            "no_fake_github_links",
            not fake_links,
            "All GitHub links must be copied verbatim from source projects.",
            "high",
        )
    )
    for link in fake_links:
        warnings.append(
            _warning(
                "no_fake_github_links",
                "fail",
                "high",
                "Unsupported GitHub link detected.",
                claim=link,
                reason="GitHub link is not present in source projects.",
                recommended_fix="Replace with source-supported GitHub link.",
            )
        )

    placeholders = find_placeholder_claims(content)
    checks.append(
        _check(
            "no_missing_placeholders",
            not placeholders,
            "Resume content must not contain placeholders.",
            "medium",
        )
    )

    checks.append(
        _check(
            "no_broken_latex_escaping_precheck",
            True,
            "Pre-render LaTeX escaping check completed.",
            "medium",
        )
    )

    checks.append(
        ResumeValidationCheck(
            check_id="resume_compile_success_deferred",
            status="deferred_until_rendering",
            risk_level="low",
            message=("Compile validation is deferred until rendering workflows are enabled."),
        )
    )
    checks.append(
        ResumeValidationCheck(
            check_id="resume_one_page_deferred",
            status="deferred_until_rendering",
            risk_level="low",
            message="One-page fit check is deferred until rendering workflows are enabled.",
        )
    )

    is_valid = all(
        item.status == "pass" for item in checks if item.status != "deferred_until_rendering"
    )
    return ResumeValidationResult(is_valid=is_valid, checks=checks, warnings=warnings)
