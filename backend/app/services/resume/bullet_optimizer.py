import re

from pydantic import BaseModel, ConfigDict, Field

from app.models.experience import ExperienceRoleExtraction
from app.models.jd import JDExtraction
from app.models.project import ProjectExtraction
from app.models.resume import ResumeEvidenceSource
from app.services.scoring.text_matcher import terms_match


class OptimizedBullet(BaseModel):
    text: str = Field(min_length=1)
    evidence_sources: list[ResumeEvidenceSource] = Field(default_factory=list)

    model_config = ConfigDict(extra="forbid")


def _clean_text(value: str) -> str:
    cleaned = value.strip()
    if not cleaned:
        return "Delivered source-backed results."
    return cleaned.rstrip(".")


def _is_current_role(dates: str) -> bool:
    lower = dates.lower()
    return "present" in lower or "current" in lower


def _action_verb(dates: str) -> str:
    return "Lead" if _is_current_role(dates) else "Led"


def _scored_sentences(sentences: list[str], jd: JDExtraction) -> list[tuple[int, str]]:
    targets = jd.required_skills + jd.required_tools + jd.responsibilities
    scored: list[tuple[int, str]] = []
    for sentence in sentences:
        score = 0
        for target in targets:
            if terms_match(target, sentence) or target.lower() in sentence.lower():
                score += 1
        scored.append((score, sentence))
    scored.sort(key=lambda item: (-item[0], item[1].lower()))
    return scored


def _metric_from_sources(metrics: list[str]) -> str | None:
    for metric in metrics:
        if re.search(r"\d", metric):
            return metric.strip()
    return None


def _build_evidence(source_kind: str, field_name: str, value: str) -> ResumeEvidenceSource:
    return ResumeEvidenceSource(
        source_kind=source_kind,
        field_name=field_name,
        source_value=value,
    )


def _format_bullet(
    *,
    action_verb: str,
    context: str,
    method: str,
    metric: str | None,
) -> str:
    if metric:
        return f"{action_verb} {_clean_text(context)} using {method}, achieving {metric}."
    return f"{action_verb} {_clean_text(context)} using {method}, delivering validated results."


def _required_experience_bullet_count(title: str) -> int:
    if title.strip().lower() == "research assistant":
        return 3
    return 2


def optimize_experience_bullets(
    role: ExperienceRoleExtraction,
    jd: JDExtraction,
) -> list[OptimizedBullet]:
    required_count = _required_experience_bullet_count(role.title)
    ranked = _scored_sentences(role.bullets, jd)
    selected = [text for _, text in ranked[:required_count]]
    if len(selected) < required_count:
        selected.extend([role.title] * (required_count - len(selected)))

    method = role.tools[0] if role.tools else "documented engineering practices"
    metric = _metric_from_sources(role.metrics)
    action = _action_verb(role.dates)

    optimized: list[OptimizedBullet] = []
    for source_text in selected:
        optimized.append(
            OptimizedBullet(
                text=_format_bullet(
                    action_verb=action,
                    context=source_text,
                    method=method,
                    metric=metric,
                ),
                evidence_sources=[
                    _build_evidence("experience", "bullets", source_text),
                    _build_evidence("experience", "title", role.title),
                    _build_evidence("experience", "company", role.company),
                    _build_evidence("experience", "dates", role.dates),
                ],
            )
        )
    return optimized


def optimize_project_bullets(
    project: ProjectExtraction,
    jd: JDExtraction,
) -> list[OptimizedBullet]:
    required_count = 2
    ranked = _scored_sentences(project.source_descriptions, jd)
    selected = [text for _, text in ranked[:required_count]]
    if len(selected) < required_count:
        selected.extend([project.name] * (required_count - len(selected)))

    method = project.tech_stack[0] if project.tech_stack else "source-backed engineering methods"
    metric = _metric_from_sources(project.metrics)

    optimized: list[OptimizedBullet] = []
    for source_text in selected:
        optimized.append(
            OptimizedBullet(
                text=_format_bullet(
                    action_verb="Built",
                    context=source_text,
                    method=method,
                    metric=metric,
                ),
                evidence_sources=[
                    _build_evidence("projects", "source_descriptions", source_text),
                    _build_evidence("projects", "name", project.name),
                ],
            )
        )
    return optimized
