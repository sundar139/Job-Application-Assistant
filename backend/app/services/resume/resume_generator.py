import re
from datetime import UTC, datetime

from app.models.experience import ExperienceRoleExtraction
from app.models.fit import FitReport
from app.models.profile import ProfileExtraction
from app.models.project import ProjectExtraction
from app.models.resume import (
    AtsKeywordCoverageReport,
    ResumeContent,
    ResumeEducationEntry,
    ResumeEvidenceSource,
    ResumeExperienceEntry,
    ResumeGenerationRequest,
    ResumeGenerationResponse,
    ResumeHeader,
    ResumeProjectEntry,
    ResumeValidationResult,
)
from app.services.resume.ats_scorer import score_ats_keyword_coverage
from app.services.resume.bullet_optimizer import (
    optimize_experience_bullets,
    optimize_project_bullets,
)
from app.services.resume.selected_project_resolver import resolve_selected_projects
from app.services.resume.skills_optimizer import build_skills_section


def _extract_latest_year(dates: str) -> int:
    years = [int(item) for item in re.findall(r"\b(19\d{2}|20\d{2})\b", dates)]
    if not years:
        return 0
    return max(years)


def _source_supported_skills(
    profile: ProfileExtraction,
    projects: list[ProjectExtraction],
    experience: list[ExperienceRoleExtraction],
) -> list[str]:
    values: list[str] = []
    values.extend(profile.skills)
    values.extend(profile.tools)
    for project in projects:
        values.extend(project.tech_stack)
    for role in experience:
        values.extend(role.tools)

    deduped: list[str] = []
    seen: set[str] = set()
    for item in values:
        key = item.strip().lower()
        if key and key not in seen:
            seen.add(key)
            deduped.append(item.strip())
    return deduped


def _header_from_profile(profile: ProfileExtraction) -> ResumeHeader:
    links = profile.links
    linkedin = next((link for link in links if "linkedin.com" in link.lower()), None)
    github = next((link for link in links if "github.com" in link.lower()), None)

    return ResumeHeader(
        full_name=profile.contact.name or "Unknown Candidate",
        email=profile.contact.email or "unknown@example.com",
        linkedin_url=linkedin,
        github_url=github,
        portfolio_url=None,
        publications_url=None,
    )


def _education_from_profile(profile: ProfileExtraction) -> list[ResumeEducationEntry]:
    entries: list[ResumeEducationEntry] = []
    for item in profile.education:
        entries.append(
            ResumeEducationEntry(
                institution=item.institution or "Unknown Institution",
                location=item.location,
                degree=item.degree,
                dates=item.dates or "Unknown Dates",
                evidence_sources=[
                    ResumeEvidenceSource(
                        source_kind="profile",
                        field_name="education",
                        source_value=item.degree,
                    )
                ],
            )
        )
    return entries


def generate_resume_content(request: ResumeGenerationRequest) -> ResumeGenerationResponse:
    fit_report: FitReport = request.fit_report
    if fit_report.overall_score < 60.0 or not fit_report.resume_generation_allowed:
        return ResumeGenerationResponse(
            blocked=True,
            reason=(
                "Resume generation is blocked because fit score is below 60 "
                "or resume generation is not allowed."
            ),
            resume_content=None,
            validation_result=ResumeValidationResult(is_valid=False),
        )

    selected_projects = resolve_selected_projects(fit_report, request.projects)

    experience_entries: list[ResumeExperienceEntry] = []
    for role in request.experience:
        optimized = optimize_experience_bullets(role, request.job_description)
        experience_entries.append(
            ResumeExperienceEntry(
                title=role.title,
                company=role.company,
                location=role.location,
                dates=role.dates,
                bullets=[item.text for item in optimized],
                evidence_sources=[
                    source
                    for item in optimized
                    for source in item.evidence_sources
                ],
            )
        )

    experience_entries.sort(key=lambda item: _extract_latest_year(item.dates), reverse=True)

    project_entries: list[ResumeProjectEntry] = []
    for item in selected_projects:
        optimized = optimize_project_bullets(item.project, request.job_description)
        project_entries.append(
            ResumeProjectEntry(
                name=item.project.name,
                tech_stack=item.project.tech_stack,
                github_url=item.project.github_url,
                relevance_score=item.relevance_score,
                bullets=[entry.text for entry in optimized],
                evidence_sources=[
                    source
                    for entry in optimized
                    for source in entry.evidence_sources
                ]
                + item.evidence_sources,
            )
        )

    skills_section = build_skills_section(
        request.job_description,
        request.profile,
        request.projects,
        request.experience,
    )

    partial_resume = ResumeContent(
        header=_header_from_profile(request.profile),
        experience=experience_entries,
        projects=project_entries,
        skills=skills_section,
        education=_education_from_profile(request.profile),
        ats_report=AtsKeywordCoverageReport(
            required_keyword_coverage_percent=0.0,
            preferred_keyword_coverage_percent=0.0,
        ),
        validation_result=ResumeValidationResult(is_valid=True),
        source_trace=[
            source
            for role in experience_entries
            for source in role.evidence_sources
        ]
        + [
            source
            for project in project_entries
            for source in project.evidence_sources
        ],
        fit_report_id=fit_report.id,
        chat_id=request.chat_id,
        generated_at=datetime.now(UTC),
    )

    ats_report = score_ats_keyword_coverage(
        jd=request.job_description,
        source_supported_skills=_source_supported_skills(
            request.profile,
            request.projects,
            request.experience,
        ),
        resume_content=partial_resume,
    )

    resume_content = partial_resume.model_copy(update={"ats_report": ats_report})

    return ResumeGenerationResponse(
        blocked=False,
        reason=None,
        resume_content=resume_content,
        validation_result=resume_content.validation_result,
    )
