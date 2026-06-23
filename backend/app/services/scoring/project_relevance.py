from app.models.fit import MatchEvidence, ProjectRelevanceScore
from app.models.jd import JDExtraction
from app.models.project import ProjectExtraction
from app.services.scoring.text_matcher import terms_match


def _unique(values: list[str]) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for value in values:
        key = value.strip().lower()
        if key and key not in seen:
            seen.add(key)
            result.append(value)
    return result


def _overlap_matches(required: list[str], candidates: list[str]) -> list[str]:
    matches: list[str] = []
    for required_value in required:
        for candidate in candidates:
            if terms_match(required_value, candidate) or (
                required_value.lower() in candidate.lower()
            ):
                matches.append(required_value)
                break
    return _unique(matches)


def _overlap_score(required: list[str], candidates: list[str]) -> tuple[float, list[str]]:
    if not required:
        return 100.0, []
    matches = _overlap_matches(required, candidates)
    return (len(matches) / len(required)) * 100.0, matches


def _scale_complexity_score(project: ProjectExtraction) -> float:
    score = 20.0
    if len(project.tech_stack) >= 3:
        score += 30.0
    if len(project.source_descriptions) >= 2:
        score += 25.0
    if project.role:
        score += 15.0
    if project.dates:
        score += 10.0
    return min(score, 100.0)


def _measurable_impact_score(project: ProjectExtraction) -> float:
    if not project.metrics:
        return 20.0
    return min(100.0, 40.0 + (len(project.metrics) * 20.0))


def score_project_relevance(
    jd: JDExtraction,
    projects: list[ProjectExtraction],
) -> tuple[list[ProjectRelevanceScore], list[str]]:
    scores: list[ProjectRelevanceScore] = []
    warnings: list[str] = []

    jd_skill_targets = _unique(
        jd.required_skills + jd.preferred_skills + jd.required_tools + jd.preferred_tools
    )

    for project in projects:
        project_candidates = _unique(project.tech_stack + project.source_descriptions)
        tool_score, matched_skills = _overlap_score(jd_skill_targets, project_candidates)

        responsibility_score, matched_responsibilities = _overlap_score(
            jd.responsibilities,
            project.source_descriptions,
        )

        domain_candidates = [project.domain] if project.domain else []
        domain_score, matched_domains = _overlap_score(jd.domain_requirements, domain_candidates)

        scale_score = _scale_complexity_score(project)
        impact_score = _measurable_impact_score(project)

        overall = (
            (tool_score * 0.35)
            + (responsibility_score * 0.25)
            + (domain_score * 0.20)
            + (scale_score * 0.10)
            + (impact_score * 0.10)
        )

        project_warnings: list[str] = []
        if project.github_url is None:
            warning = f"Project '{project.name}' has no GitHub URL"
            warnings.append(warning)
            project_warnings.append(warning)

        evidence = [
            MatchEvidence(field_name="project_name", source_value=project.name),
            MatchEvidence(field_name="tech_stack", source_value=", ".join(project.tech_stack)),
        ]

        scores.append(
            ProjectRelevanceScore(
                project_name=project.name,
                github_url=project.github_url,
                overall_score=round(overall, 2),
                tool_skill_overlap_score=round(tool_score, 2),
                responsibility_overlap_score=round(responsibility_score, 2),
                domain_similarity_score=round(domain_score, 2),
                scale_complexity_score=round(scale_score, 2),
                measurable_impact_score=round(impact_score, 2),
                matched_skills=matched_skills,
                matched_responsibilities=matched_responsibilities,
                matched_domains=matched_domains,
                evidence=evidence,
                ranking_reason=(
                    "Deterministic weighted overlap across skills, responsibilities, "
                    "domain, scale, and impact."
                ),
                warnings=project_warnings,
            )
        )

    ranked = sorted(
        scores,
        key=lambda item: (
            -item.overall_score,
            -item.tool_skill_overlap_score,
            -item.responsibility_overlap_score,
            item.project_name.lower(),
        ),
    )

    return ranked, warnings
