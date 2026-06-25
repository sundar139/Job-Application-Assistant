from app.models.experience import ExperienceRoleExtraction
from app.models.fit import (
    DimensionScore,
    FitReport,
    MatchedItem,
    MatchEvidence,
    MissingItem,
    ProjectRelevanceScore,
    recommendation_for,
    score_band_for,
)
from app.models.jd import JDExtraction
from app.models.profile import ProfileExtraction
from app.models.project import ProjectExtraction
from app.models.structured_common import EvidenceItem
from app.services.scoring.project_relevance import score_project_relevance
from app.services.scoring.skill_matcher import match_jd_skills_and_tools
from app.services.scoring.text_matcher import terms_match

DIMENSION_WEIGHTS = {
    "Essential skills and tools alignment": 40.0,
    "Project relevance": 20.0,
    "Experience and seniority alignment": 15.0,
    "Domain and industry relevance": 10.0,
    "Education, location, and work authorization fit": 10.0,
    "Soft skills, leadership, and communication evidence": 5.0,
}


def _clamp(value: float) -> float:
    return max(0.0, min(100.0, value))


def _match_evidence_from_items(items: list[EvidenceItem]) -> list[MatchEvidence]:
    """Convert structured extraction evidence into fit-report match evidence.

    ``ExperienceRoleExtraction.evidence`` holds ``EvidenceItem`` objects, but
    ``MatchedItem`` expects ``MatchEvidence``. Passing the former directly (only
    safe when the list is empty) raises a validation error on real extraction
    output, so the two shapes must be mapped explicitly.
    """
    return [
        MatchEvidence(
            field_name=item.field_name,
            source_value=item.evidence_text,
            matched_value=item.extracted_value,
            source_kind=item.source_kind,
            source_document_id=item.source_document_id,
            source_filename=item.source_filename,
        )
        for item in items
    ]


def _weighted(raw: float, weight: float) -> float:
    return round((raw * weight) / 100.0, 2)


def _simple_match(target: str, candidates: list[str]) -> bool:
    return any(
        terms_match(target, candidate) or target.lower() in candidate.lower()
        for candidate in candidates
    )


def _skills_dimension(
    jd: JDExtraction,
    profile: ProfileExtraction,
    projects: list[ProjectExtraction],
    experience: list[ExperienceRoleExtraction],
) -> tuple[DimensionScore, list[str], list[MatchEvidence]]:
    result = match_jd_skills_and_tools(jd, profile, projects, experience)
    required_total = len(jd.required_skills + jd.required_tools)
    required_rate = 1.0
    if required_total:
        required_rate = len(result["required_matched"]) / required_total

    preferred_total = len(jd.preferred_skills + jd.preferred_tools)
    preferred_rate = 0.0
    if preferred_total:
        preferred_rate = len(result["preferred_matched"]) / preferred_total

    raw = _clamp((required_rate * 90.0) + (preferred_rate * 10.0))
    evidence = [
        evidence_item
        for matched in result["required_matched"] + result["preferred_matched"]
        for evidence_item in matched.evidence
    ]

    dimension = DimensionScore(
        name="Essential skills and tools alignment",
        weight=DIMENSION_WEIGHTS["Essential skills and tools alignment"],
        raw_score=round(raw, 2),
        weighted_score=_weighted(
            raw,
            DIMENSION_WEIGHTS["Essential skills and tools alignment"],
        ),
        matched_items=result["required_matched"] + result["preferred_matched"],
        missing_items=result["required_missing"],
        explanation=(
            "Deterministic required/preferred skill and tool overlap across "
            "profile, projects, and experience."
        ),
    )
    return dimension, [item.item for item in result["required_missing"]], evidence


def _project_dimension(
    jd: JDExtraction,
    projects: list[ProjectExtraction],
) -> tuple[DimensionScore, list[ProjectRelevanceScore], list[str]]:
    ranked_scores, warnings = score_project_relevance(jd, projects)
    if not ranked_scores:
        raw = 0.0
    else:
        top = ranked_scores[:4]
        raw = _clamp(sum(item.overall_score for item in top) / len(top))

    matched_items = [
        MatchedItem(
            item=item.project_name,
            evidence=[
                MatchEvidence(
                    field_name="project_relevance",
                    source_value=item.project_name,
                    matched_value=str(item.overall_score),
                    source_kind="projects",
                )
            ],
        )
        for item in ranked_scores
    ]

    dimension = DimensionScore(
        name="Project relevance",
        weight=DIMENSION_WEIGHTS["Project relevance"],
        raw_score=round(raw, 2),
        weighted_score=_weighted(raw, DIMENSION_WEIGHTS["Project relevance"]),
        matched_items=matched_items,
        missing_items=[],
        explanation="Deterministic weighted project relevance aggregation.",
    )
    return dimension, ranked_scores, warnings


def _experience_dimension(
    jd: JDExtraction,
    experience: list[ExperienceRoleExtraction],
) -> tuple[DimensionScore, list[str]]:
    warnings: list[str] = []
    role_count = len(experience)

    if role_count >= 3:
        raw = 100.0
    elif role_count == 2:
        raw = 90.0
    elif role_count == 1:
        raw = 55.0
    else:
        raw = 0.0

    if jd.seniority_level and "senior" in jd.seniority_level.lower() and role_count < 2:
        raw -= 25.0

    raw = _clamp(raw)

    dimension = DimensionScore(
        name="Experience and seniority alignment",
        weight=DIMENSION_WEIGHTS["Experience and seniority alignment"],
        raw_score=round(raw, 2),
        weighted_score=_weighted(raw, DIMENSION_WEIGHTS["Experience and seniority alignment"]),
        matched_items=[
            MatchedItem(item=role.title, evidence=_match_evidence_from_items(role.evidence))
            for role in experience
        ],
        missing_items=[],
        explanation="Deterministic role-count and seniority requirement alignment.",
    )
    return dimension, warnings


def _domain_dimension(
    jd: JDExtraction,
    profile: ProfileExtraction,
    projects: list[ProjectExtraction],
) -> DimensionScore:
    requirements = jd.domain_requirements
    candidates = list(profile.domains)
    candidates.extend(project.domain for project in projects if project.domain)

    if not requirements:
        raw = 100.0
        matched: list[str] = []
    else:
        matched = [item for item in requirements if _simple_match(item, candidates)]
        raw = _clamp((len(matched) / len(requirements)) * 100.0)

    missing = [item for item in requirements if item not in matched]
    return DimensionScore(
        name="Domain and industry relevance",
        weight=DIMENSION_WEIGHTS["Domain and industry relevance"],
        raw_score=round(raw, 2),
        weighted_score=_weighted(raw, DIMENSION_WEIGHTS["Domain and industry relevance"]),
        matched_items=[MatchedItem(item=item) for item in matched],
        missing_items=[
            MissingItem(item=item, reason="No deterministic domain match")
            for item in missing
        ],
        explanation="Deterministic domain overlap using profile and project domains.",
    )


def _education_location_auth_dimension(
    jd: JDExtraction,
    profile: ProfileExtraction,
) -> tuple[DimensionScore, list[str], list[str]]:
    warnings: list[str] = []
    critical_gaps: list[str] = []

    checks = 0
    matches = 0
    if jd.degree_requirements:
        checks += 1
        edu_text = " ".join(item.degree for item in profile.education)
        if any(req.lower() in edu_text.lower() for req in jd.degree_requirements):
            matches += 1
        else:
            critical_gaps.append("Degree requirement mismatch")

    if jd.location:
        checks += 1
        profile_location = profile.contact.location or ""
        if profile_location and jd.location.lower() in profile_location.lower():
            matches += 1

    if jd.work_authorization_constraints:
        checks += 1
        warnings.append(
            "Work authorization requirement present but profile has no explicit "
            "authorization field."
        )
        critical_gaps.append("Work authorization requirement not verified")

    raw = 100.0 if checks == 0 else _clamp((matches / checks) * 100.0)
    dimension = DimensionScore(
        name="Education, location, and work authorization fit",
        weight=DIMENSION_WEIGHTS["Education, location, and work authorization fit"],
        raw_score=round(raw, 2),
        weighted_score=_weighted(
            raw,
            DIMENSION_WEIGHTS["Education, location, and work authorization fit"],
        ),
        matched_items=[],
        missing_items=[MissingItem(item=item, reason=item) for item in critical_gaps],
        explanation="Deterministic checks across education, location, and authorization.",
    )
    return dimension, warnings, critical_gaps


def _soft_skills_dimension(
    jd: JDExtraction,
    profile: ProfileExtraction,
    experience: list[ExperienceRoleExtraction],
) -> DimensionScore:
    requirements = jd.soft_skills + jd.leadership_requirements
    if not requirements:
        raw = 100.0
        matched: list[str] = []
    else:
        corpus = list(profile.skills)
        corpus.extend(bullet for role in experience for bullet in role.bullets)
        matched = [item for item in requirements if _simple_match(item, corpus)]
        raw = _clamp((len(matched) / len(requirements)) * 100.0)

    missing = [item for item in requirements if item not in matched]
    return DimensionScore(
        name="Soft skills, leadership, and communication evidence",
        weight=DIMENSION_WEIGHTS["Soft skills, leadership, and communication evidence"],
        raw_score=round(raw, 2),
        weighted_score=_weighted(
            raw,
            DIMENSION_WEIGHTS["Soft skills, leadership, and communication evidence"],
        ),
        matched_items=[MatchedItem(item=item) for item in matched],
        missing_items=[
            MissingItem(item=item, reason="No deterministic evidence")
            for item in missing
        ],
        explanation="Deterministic soft-skill and leadership evidence matching.",
    )


def _timeline_for_gap_count(gap_count: int) -> str:
    if gap_count <= 2:
        return "1-2 weeks"
    if gap_count <= 5:
        return "3-6 weeks"
    return "2-4 months"


def _unique(values: list[str]) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for value in values:
        key = value.strip().lower()
        if key and key not in seen:
            seen.add(key)
            result.append(value)
    return result


def score_fit_report(
    *,
    jd: JDExtraction,
    profile: ProfileExtraction,
    projects: list[ProjectExtraction],
    experience: list[ExperienceRoleExtraction],
    chat_id: str | None = None,
) -> FitReport:
    warnings: list[str] = []

    skills_dimension, skill_gaps, skill_evidence = _skills_dimension(
        jd,
        profile,
        projects,
        experience,
    )
    project_dimension, project_scores, project_warnings = _project_dimension(jd, projects)
    experience_dimension, experience_warnings = _experience_dimension(jd, experience)
    domain_dimension = _domain_dimension(jd, profile, projects)
    edu_dimension, edu_warnings, edu_gaps = _education_location_auth_dimension(jd, profile)
    soft_dimension = _soft_skills_dimension(jd, profile, experience)

    warnings.extend(project_warnings)
    warnings.extend(experience_warnings)
    warnings.extend(edu_warnings)

    dimensions = [
        skills_dimension,
        project_dimension,
        experience_dimension,
        domain_dimension,
        edu_dimension,
        soft_dimension,
    ]

    overall_score = round(sum(item.weighted_score for item in dimensions), 2)
    score_band = score_band_for(overall_score)
    recommendation = recommendation_for(overall_score)

    resume_allowed = overall_score >= 60.0
    cover_allowed = overall_score >= 60.0

    top_candidates = []
    if overall_score >= 60.0 and len(project_scores) >= 4:
        top_candidates = project_scores[:4]

    critical_gaps = _unique(skill_gaps + edu_gaps)
    if overall_score < 60.0:
        warnings.append(
            "Low-fit score blocks resume and cover letter generation until critical "
            "gaps are addressed."
        )

    strengths = [
        f"Strong {item.name.lower()} ({item.raw_score:.1f})"
        for item in dimensions
        if item.raw_score >= 70.0
    ]

    action_plan = [f"Resolve gap: {gap}" for gap in critical_gaps[:4]]
    if not action_plan:
        action_plan = ["Maintain strengths and re-check fit with updated role evidence."]

    timeline_estimate = None
    if overall_score < 60.0:
        timeline_estimate = _timeline_for_gap_count(len(critical_gaps))

    reality_check = (
        "Score is deterministic from structured matching and does not depend on "
        "live model scoring."
    )

    return FitReport(
        chat_id=chat_id,
        overall_score=overall_score,
        score_band=score_band,
        recommendation=recommendation,
        resume_generation_allowed=resume_allowed,
        cover_letter_generation_allowed=cover_allowed,
        dimension_scores=dimensions,
        strengths=strengths,
        critical_gaps=critical_gaps,
        reality_check=reality_check,
        action_plan=action_plan,
        timeline_estimate=timeline_estimate,
        project_relevance_scores=project_scores,
        top_project_candidates=top_candidates,
        warnings=warnings,
        evidence=skill_evidence,
    )


def generate_fit_report(
    *,
    job_description: JDExtraction,
    profile: ProfileExtraction,
    projects: list[ProjectExtraction],
    experience: list[ExperienceRoleExtraction],
    chat_id: str | None = None,
) -> FitReport:
    return score_fit_report(
        jd=job_description,
        profile=profile,
        projects=projects,
        experience=experience,
        chat_id=chat_id,
    )
