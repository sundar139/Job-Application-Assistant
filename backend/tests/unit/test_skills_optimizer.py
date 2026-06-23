from app.models.experience import ExperienceRoleExtraction
from app.models.jd import JDExtraction
from app.models.profile import (
    ProfileContact,
    ProfileEducationEntry,
    ProfileExperienceEntry,
    ProfileExtraction,
)
from app.models.project import ProjectExtraction
from app.services.resume.skills_optimizer import build_skills_section


def _profile() -> ProfileExtraction:
    return ProfileExtraction(
        contact=ProfileContact(name="Alex Rivera", email="alex@example.com"),
        education=[
            ProfileEducationEntry(
                degree="BSc Computer Science",
                institution="Georgia State University",
                dates="2014-2018",
            )
        ],
        experience_roles=[
            ProfileExperienceEntry(
                title="Machine Learning Engineer",
                employer="Meridian Labs",
                dates="2021-Present",
            )
        ],
        skills=["Python", "RAG", "Machine Learning"],
        tools=["FastAPI", "Docker", "PostgreSQL", "MLflow"],
        domains=["Healthcare"],
    )


def _projects() -> list[ProjectExtraction]:
    return [
        ProjectExtraction(
            name="Claims Triage Copilot",
            tech_stack=["LangChain", "Vector Databases"],
            source_descriptions=["Built RAG workflows"],
        )
    ]


def _experience() -> list[ExperienceRoleExtraction]:
    return [
        ExperienceRoleExtraction(
            title="Machine Learning Engineer",
            company="Meridian Labs",
            dates="2021-Present",
            bullets=["Built deterministic APIs"],
            tools=["Python", "FastAPI"],
        )
    ]


def test_required_jd_skills_that_exist_in_sources_appear() -> None:
    jd = JDExtraction(required_skills=["Python", "RAG"], required_tools=["FastAPI"])
    section = build_skills_section(jd, _profile(), _projects(), _experience())
    flattened = {skill for skills in section.categories.values() for skill in skills}
    assert "Python" in flattened
    assert "RAG" in flattened
    assert "FastAPI" in flattened


def test_unsupported_jd_skills_do_not_appear() -> None:
    jd = JDExtraction(required_skills=["Kubernetes"])
    section = build_skills_section(jd, _profile(), _projects(), _experience())
    flattened = {skill for skills in section.categories.values() for skill in skills}
    assert "Kubernetes" not in flattened


def test_at_least_six_canonical_categories_exist() -> None:
    jd = JDExtraction(required_skills=["Python"])
    section = build_skills_section(jd, _profile(), _projects(), _experience())
    assert len(section.categories) >= 6


def test_skills_are_deterministic() -> None:
    jd = JDExtraction(required_skills=["Python", "RAG"], required_tools=["FastAPI"])
    first = build_skills_section(jd, _profile(), _projects(), _experience())
    second = build_skills_section(jd, _profile(), _projects(), _experience())
    assert first.model_dump() == second.model_dump()


def test_no_unsupported_tool_is_added() -> None:
    jd = JDExtraction(required_tools=["Snowflake"])
    section = build_skills_section(jd, _profile(), _projects(), _experience())
    flattened = {skill for skills in section.categories.values() for skill in skills}
    assert "Snowflake" not in flattened
