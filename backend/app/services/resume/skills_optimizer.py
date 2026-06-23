from app.models.experience import ExperienceRoleExtraction
from app.models.jd import JDExtraction
from app.models.profile import ProfileExtraction
from app.models.project import ProjectExtraction
from app.models.resume import (
    CANONICAL_SKILL_CATEGORIES,
    ResumeEvidenceSource,
    ResumeSkillsSection,
)

_CATEGORY_RULES = {
    "Agentic AI & LLM Orchestration": (
        "rag",
        "llm",
        "langchain",
        "vector",
        "prompt",
        "agent",
    ),
    "ML & Deep Learning": (
        "machine learning",
        "deep learning",
        "pytorch",
        "tensorflow",
        "model",
        "ml",
    ),
    "Cloud & Deployment": (
        "aws",
        "azure",
        "gcp",
        "docker",
        "kubernetes",
        "deployment",
    ),
    "Data Engineering & Databases": (
        "sql",
        "postgres",
        "database",
        "airflow",
        "spark",
        "etl",
        "warehouse",
    ),
    "MLOps & Observability": (
        "mlflow",
        "monitor",
        "observability",
        "experiment",
        "tracking",
        "ci/cd",
    ),
    "Programming & Tools": (
        "python",
        "java",
        "go",
        "rust",
        "fastapi",
        "git",
        "pandas",
    ),
}


def _normalize(value: str) -> str:
    return value.strip()


def _source_skill_pool(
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

    seen: set[str] = set()
    unique: list[str] = []
    for item in values:
        normalized = _normalize(item)
        key = normalized.lower()
        if key and key not in seen:
            seen.add(key)
            unique.append(normalized)
    return unique


def _category_for_skill(skill: str) -> str:
    lower = skill.lower()
    for category, terms in _CATEGORY_RULES.items():
        if any(term in lower for term in terms):
            return category
    return "Programming & Tools"


def build_skills_section(
    jd: JDExtraction,
    profile: ProfileExtraction,
    projects: list[ProjectExtraction],
    experience: list[ExperienceRoleExtraction],
) -> ResumeSkillsSection:
    source_skills = _source_skill_pool(profile, projects, experience)
    source_lookup = {item.lower(): item for item in source_skills}

    required_supported: list[str] = []
    for required in jd.required_skills + jd.required_tools:
        key = required.lower()
        if key in source_lookup:
            required_supported.append(source_lookup[key])

    ordered = required_supported + sorted(
        [item for item in source_skills if item not in required_supported],
        key=str.lower,
    )

    categories = {category: [] for category in CANONICAL_SKILL_CATEGORIES}
    evidence_support: dict[str, list[ResumeEvidenceSource]] = {}

    assigned: set[str] = set()
    for skill in ordered:
        key = skill.lower()
        if key in assigned:
            continue
        category = _category_for_skill(skill)
        categories[category].append(skill)
        evidence_support[skill] = [
            ResumeEvidenceSource(
                source_kind="profile_or_project_or_experience",
                field_name="skill_or_tool",
                source_value=skill,
            )
        ]
        assigned.add(key)

    return ResumeSkillsSection(categories=categories, evidence_support=evidence_support)
