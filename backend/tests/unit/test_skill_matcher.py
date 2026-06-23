from app.models.experience import ExperienceRoleExtraction
from app.models.jd import JDExtraction
from app.models.profile import ProfileContact, ProfileExtraction
from app.models.project import ProjectExtraction
from app.services.scoring.skill_matcher import match_jd_skills_and_tools


def _sample_profile() -> ProfileExtraction:
    return ProfileExtraction(
        contact=ProfileContact(name="Alex"),
        skills=["PYTHON", "Machine Learning"],
        tools=["FastAPI"],
    )


def _sample_projects() -> list[ProjectExtraction]:
    return [
        ProjectExtraction(
            name="RAG Assistant",
            tech_stack=["LangChain", "PostgreSQL"],
            source_descriptions=["Built Retrieval-Augmented Generation pipelines."],
        )
    ]


def _sample_experience() -> list[ExperienceRoleExtraction]:
    return [
        ExperienceRoleExtraction(
            title="ML Engineer",
            company="Meridian Labs",
            dates="2022 - Present",
            bullets=["Implemented natural language processing pipelines."],
            tools=["Docker"],
        )
    ]


def test_exact_and_case_insensitive_skill_match() -> None:
    jd = JDExtraction(required_skills=["Python"], required_tools=["FastAPI"])
    result = match_jd_skills_and_tools(
        jd,
        _sample_profile(),
        _sample_projects(),
        _sample_experience(),
    )

    matched_items = [item.item for item in result["required_matched"]]
    assert "Python" in matched_items
    assert "FastAPI" in matched_items


def test_synonym_skill_match() -> None:
    jd = JDExtraction(required_skills=["RAG", "NLP"])
    result = match_jd_skills_and_tools(
        jd,
        _sample_profile(),
        _sample_projects(),
        _sample_experience(),
    )

    matched_items = [item.item for item in result["required_matched"]]
    assert "RAG" in matched_items
    assert "NLP" in matched_items


def test_unsupported_skill_remains_missing_and_no_fabricated_match() -> None:
    jd = JDExtraction(required_skills=["Kubernetes"])
    result = match_jd_skills_and_tools(
        jd,
        _sample_profile(),
        _sample_projects(),
        _sample_experience(),
    )

    assert result["required_matched"] == []
    assert result["required_missing"][0].item == "Kubernetes"


def test_evidence_keeps_original_source_value() -> None:
    jd = JDExtraction(required_skills=["Python"])
    result = match_jd_skills_and_tools(
        jd,
        _sample_profile(),
        _sample_projects(),
        _sample_experience(),
    )

    evidence = result["required_matched"][0].evidence[0]
    assert evidence.source_value == "PYTHON"
