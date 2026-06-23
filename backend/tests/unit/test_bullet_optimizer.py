from app.models.experience import ExperienceRoleExtraction
from app.models.jd import JDExtraction
from app.models.project import ProjectExtraction
from app.services.resume.bullet_optimizer import (
    optimize_experience_bullets,
    optimize_project_bullets,
)


def _jd() -> JDExtraction:
    return JDExtraction(
        required_skills=["Python", "RAG"],
        required_tools=["FastAPI"],
        responsibilities=["Build AI-enabled enterprise applications"],
    )


def test_research_assistant_has_exactly_three_bullets() -> None:
    role = ExperienceRoleExtraction(
        title="Research Assistant",
        company="Georgia State University",
        dates="Jan 2020 - Dec 2020",
        bullets=[
            "Built retrieval pipelines with Python.",
            "Tested model performance with deterministic methods.",
            "Documented experiment outputs.",
            "Presented findings to stakeholders.",
        ],
        tools=["Python"],
        metrics=["14% precision improvement"],
    )
    optimized = optimize_experience_bullets(role, _jd())
    assert len(optimized) == 3


def test_non_research_role_has_exactly_two_bullets() -> None:
    role = ExperienceRoleExtraction(
        title="Machine Learning Engineer",
        company="Meridian Labs",
        dates="Jan 2021 - Present",
        bullets=["Built deterministic APIs.", "Improved retrieval precision."],
        tools=["FastAPI"],
        metrics=["32% reduction"],
    )
    optimized = optimize_experience_bullets(role, _jd())
    assert len(optimized) == 2


def test_projects_have_exactly_two_bullets() -> None:
    project = ProjectExtraction(
        name="Claims Triage Copilot",
        tech_stack=["Python"],
        source_descriptions=[
            "Built retrieval augmented generation endpoints.",
            "Designed deterministic validation workflows.",
        ],
        metrics=["18% precision improvement"],
    )
    optimized = optimize_project_bullets(project, _jd())
    assert len(optimized) == 2


def test_fake_metric_is_not_created() -> None:
    role = ExperienceRoleExtraction(
        title="Engineer",
        company="Northwind",
        dates="Jan 2019 - Dec 2020",
        bullets=["Implemented NLP services.", "Refined API workflows."],
        tools=["Python"],
        metrics=["quality increase"],
    )
    optimized = optimize_experience_bullets(role, _jd())
    assert all("achieving" not in item.text.lower() for item in optimized)


def test_source_supported_metric_can_be_used() -> None:
    role = ExperienceRoleExtraction(
        title="Engineer",
        company="Northwind",
        dates="Jan 2019 - Dec 2020",
        bullets=["Implemented NLP services.", "Refined API workflows."],
        tools=["Python"],
        metrics=["14% precision improvement"],
    )
    optimized = optimize_experience_bullets(role, _jd())
    assert any("14% precision improvement" in item.text for item in optimized)


def test_each_generated_bullet_has_evidence() -> None:
    project = ProjectExtraction(
        name="Contract Intelligence Assistant",
        tech_stack=["FastAPI"],
        source_descriptions=["Built deterministic APIs.", "Maintained retrieval workflows."],
        metrics=[],
    )
    optimized = optimize_project_bullets(project, _jd())
    assert all(item.evidence_sources for item in optimized)


def test_no_bullet_includes_unsupported_profile_entities() -> None:
    role = ExperienceRoleExtraction(
        title="Machine Learning Engineer",
        company="Meridian Labs",
        dates="Jan 2021 - Present",
        bullets=["Built deterministic APIs.", "Improved retrieval precision."],
        tools=["FastAPI"],
        metrics=["32% reduction"],
    )
    optimized = optimize_experience_bullets(role, _jd())
    forbidden = ["CISSP", "PhD", "FakeCorp"]
    for bullet in optimized:
        assert all(token not in bullet.text for token in forbidden)
