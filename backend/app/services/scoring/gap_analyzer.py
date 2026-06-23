from app.models.fit import FitReport, GapAnalysis, LowFitActionPlan

_CATEGORY_KEYWORDS: dict[str, tuple[str, ...]] = {
    "skills_tools": (
        "python",
        "rag",
        "llm",
        "langchain",
        "vector",
        "rust",
        "go",
        "kubernetes",
        "terraform",
        "kafka",
        "docker",
        "fastapi",
        "spark",
        "airflow",
    ),
    "experience_seniority": ("experience", "seniority", "years"),
    "domain": (
        "healthcare",
        "enterprise",
        "manufacturing",
        "automotive",
        "embedded",
        "domain",
    ),
    "education_authorization_location": (
        "degree",
        "phd",
        "authorization",
        "location",
        "work authorization",
    ),
    "soft_skills": (
        "communication",
        "leadership",
        "collaboration",
        "management",
    ),
}


def _normalize_gap(value: str) -> str:
    return value.strip()


def _dedupe(values: list[str]) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for value in values:
        normalized = _normalize_gap(value)
        key = normalized.lower()
        if key and key not in seen:
            seen.add(key)
            result.append(normalized)
    return result


def _categorize_gap(gap: str) -> str:
    lower = gap.lower()
    for category, keywords in _CATEGORY_KEYWORDS.items():
        if any(keyword in lower for keyword in keywords):
            return category
    return "other"


def estimate_timeline(grouped_gaps: dict[str, list[str]]) -> str | None:
    total_gaps = sum(len(items) for items in grouped_gaps.values())
    if total_gaps == 0:
        return None
    if total_gaps <= 2:
        return "1-2 weeks"
    if total_gaps <= 5:
        return "3-6 weeks"
    return "2-4 months"


def analyze_fit_gaps(report: FitReport) -> GapAnalysis:
    merged = list(report.critical_gaps)
    for dimension in report.dimension_scores:
        for missing in dimension.missing_items:
            merged.append(missing.item)

    critical = _dedupe(merged)
    grouped: dict[str, list[str]] = {}
    for gap in critical:
        category = _categorize_gap(gap)
        grouped.setdefault(category, []).append(gap)

    return GapAnalysis(
        critical_gaps=critical,
        grouped_gaps=grouped,
        timeline_estimate=estimate_timeline(grouped),
    )


def build_low_fit_action_plan(gap_analysis: GapAnalysis) -> list[LowFitActionPlan]:
    plans: list[LowFitActionPlan] = []
    for category, gaps in gap_analysis.grouped_gaps.items():
        actions = [f"Close gap: {item}" for item in gaps[:3]]
        plans.append(
            LowFitActionPlan(
                category=category,
                actions=actions,
                timeline=gap_analysis.timeline_estimate,
            )
        )
    return plans