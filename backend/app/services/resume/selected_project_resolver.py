from pydantic import BaseModel, ConfigDict, Field

from app.models.fit import FitReport, ProjectRelevanceScore
from app.models.project import ProjectExtraction
from app.models.resume import ResumeEvidenceSource


class ResolvedSelectedProject(BaseModel):
    project: ProjectExtraction
    relevance_score: float = Field(ge=0.0, le=100.0)
    evidence_sources: list[ResumeEvidenceSource] = Field(default_factory=list)

    model_config = ConfigDict(extra="forbid")


def _normalize_name(value: str) -> str:
    return value.strip().lower()


def _project_evidence(
    project: ProjectExtraction,
    relevance: ProjectRelevanceScore,
) -> list[ResumeEvidenceSource]:
    evidence = [
        ResumeEvidenceSource(
            source_kind="projects",
            field_name="name",
            source_value=project.name,
        ),
        ResumeEvidenceSource(
            source_kind="fit_report",
            field_name="project_relevance",
            source_value=relevance.project_name,
        ),
    ]
    for item in project.evidence:
        evidence.append(
            ResumeEvidenceSource(
                source_kind=item.source_kind or "projects",
                field_name=item.field_name,
                source_value=item.source_value,
                source_document_id=item.source_document_id,
                source_filename=item.source_filename,
            )
        )
    return evidence


def _resolve_from_relevance(
    relevance_items: list[ProjectRelevanceScore],
    projects: list[ProjectExtraction],
) -> list[ResolvedSelectedProject]:
    project_by_name = {_normalize_name(project.name): project for project in projects}

    resolved: list[ResolvedSelectedProject] = []
    seen: set[str] = set()
    for item in relevance_items:
        key = _normalize_name(item.project_name)
        if key in seen:
            continue
        source_project = project_by_name.get(key)
        if source_project is None:
            continue
        seen.add(key)
        resolved.append(
            ResolvedSelectedProject(
                project=source_project,
                relevance_score=item.overall_score,
                evidence_sources=_project_evidence(source_project, item),
            )
        )

    return resolved


def resolve_selected_projects(
    fit_report: FitReport,
    source_projects: list[ProjectExtraction],
) -> list[ResolvedSelectedProject]:
    if len(source_projects) < 4:
        raise ValueError("At least 4 source projects are required for resume generation")

    top_candidates = fit_report.top_project_candidates
    if len(top_candidates) == 4:
        resolved = _resolve_from_relevance(top_candidates, source_projects)
        if len(resolved) == 4:
            return resolved

    if fit_report.resume_generation_allowed and fit_report.overall_score >= 60.0:
        ranked = fit_report.project_relevance_scores
        resolved = _resolve_from_relevance(ranked, source_projects)
        if len(resolved) >= 4:
            return resolved[:4]

    raise ValueError("Unable to resolve exactly 4 projects from fit report and source projects")
