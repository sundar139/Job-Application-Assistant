from app.models.jd import JDExtraction
from app.models.resume import AtsKeywordCoverageReport, ResumeContent


def _collect_resume_locations(content: ResumeContent) -> dict[str, list[str]]:
    locations: dict[str, list[str]] = {}

    def _record(text: str, location: str) -> None:
        lower = text.lower()
        if lower not in locations:
            locations[lower] = []
        locations[lower].append(location)

    for idx, role in enumerate(content.experience):
        _record(role.title, f"experience[{idx}].title")
        for bullet_idx, bullet in enumerate(role.bullets):
            _record(bullet, f"experience[{idx}].bullets[{bullet_idx}]")

    for idx, project in enumerate(content.projects):
        _record(project.name, f"projects[{idx}].name")
        for tool in project.tech_stack:
            _record(tool, f"projects[{idx}].tech_stack")
        for bullet_idx, bullet in enumerate(project.bullets):
            _record(bullet, f"projects[{idx}].bullets[{bullet_idx}]")

    for category, skills in content.skills.categories.items():
        for skill in skills:
            _record(skill, f"skills[{category}]")

    return locations


def _coverage_percent(matched: int, total: int) -> float:
    if total == 0:
        return 100.0
    return round((matched / total) * 100.0, 2)


def score_ats_keyword_coverage(
    *,
    jd: JDExtraction,
    source_supported_skills: list[str],
    resume_content: ResumeContent,
) -> AtsKeywordCoverageReport:
    locations = _collect_resume_locations(resume_content)
    source_supported_lookup = {item.lower(): item for item in source_supported_skills}

    required_keywords = jd.required_skills + jd.required_tools
    preferred_keywords = jd.preferred_skills + jd.preferred_tools

    supported_required: list[str] = []
    unsupported_required: list[str] = []
    for keyword in required_keywords:
        key = keyword.lower()
        if key in source_supported_lookup:
            supported_required.append(source_supported_lookup[key])
        else:
            unsupported_required.append(keyword)

    matched_supported_required: list[str] = []
    missing_supported_required: list[str] = []
    matched_locations: dict[str, list[str]] = {}

    for keyword in supported_required:
        key = keyword.lower()
        keyword_locations = []
        for observed_text, observed_locations in locations.items():
            if key in observed_text:
                keyword_locations.extend(observed_locations)
        if keyword_locations:
            matched_supported_required.append(keyword)
            matched_locations[keyword] = sorted(set(keyword_locations))
        else:
            missing_supported_required.append(keyword)

    supported_preferred = [
        source_supported_lookup[keyword.lower()]
        for keyword in preferred_keywords
        if keyword.lower() in source_supported_lookup
    ]
    matched_preferred = 0
    for keyword in supported_preferred:
        key = keyword.lower()
        if any(key in observed_text for observed_text in locations):
            matched_preferred += 1

    required_coverage = _coverage_percent(
        len(matched_supported_required),
        len(supported_required),
    )
    preferred_coverage = _coverage_percent(matched_preferred, len(supported_preferred))

    warnings: list[str] = []
    if missing_supported_required:
        warnings.append(
            "Missing source-supported required keywords: "
            + ", ".join(sorted(set(missing_supported_required)))
        )
    if required_coverage < 80.0 and supported_required:
        warnings.append("Required keyword coverage is below 80% target.")

    return AtsKeywordCoverageReport(
        required_keyword_coverage_percent=required_coverage,
        preferred_keyword_coverage_percent=preferred_coverage,
        supported_required_keywords=sorted(set(supported_required)),
        missing_supported_required_keywords=sorted(set(missing_supported_required)),
        unsupported_required_keywords=sorted(set(unsupported_required)),
        matched_locations=matched_locations,
        warnings=warnings,
    )
