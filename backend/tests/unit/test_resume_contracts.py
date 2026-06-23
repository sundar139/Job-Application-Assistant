import json

import pytest
from pydantic import ValidationError

from app.models.resume import (
    AtsKeywordCoverageReport,
    ResumeContent,
    ResumeEducationEntry,
    ResumeEvidenceSource,
    ResumeExperienceEntry,
    ResumeHeader,
    ResumeProjectEntry,
    ResumeSkillsSection,
    ResumeValidationResult,
)
from app.validators.resume_validation import export_resume_schemas


def _evidence() -> ResumeEvidenceSource:
    return ResumeEvidenceSource(
        source_kind="projects",
        field_name="tech_stack",
        source_value="Python",
    )


def _skills_section() -> ResumeSkillsSection:
    return ResumeSkillsSection(
        categories={
            "Agentic AI & LLM Orchestration": ["RAG"],
            "ML & Deep Learning": ["PyTorch"],
            "Cloud & Deployment": ["Docker"],
            "Data Engineering & Databases": ["PostgreSQL"],
            "MLOps & Observability": ["MLflow"],
            "Programming & Tools": ["Python"],
        },
        evidence_support={"Python": [_evidence()]},
    )


def _resume(experience_title: str = "Machine Learning Engineer") -> ResumeContent:
    return ResumeContent(
        header=ResumeHeader(full_name="Alex Rivera", email="alex@example.com"),
        experience=[
            ResumeExperienceEntry(
                title=experience_title,
                company="Meridian Labs",
                location="Atlanta, Georgia",
                dates="2021 - Present",
                bullets=[
                    "Built deterministic AI workflows with Python and FastAPI.",
                    "Improved model serving reliability with containerized deployments.",
                ]
                if experience_title != "Research Assistant"
                else [
                    "Researched retrieval workflows for enterprise AI systems.",
                    "Implemented reproducible experiments with Python pipelines.",
                    "Documented findings for technical stakeholders.",
                ],
                evidence_sources=[_evidence()],
            )
        ],
        projects=[
            ResumeProjectEntry(
                name=f"Project {idx}",
                tech_stack=["Python", "FastAPI"],
                github_url=f"https://github.com/example/project-{idx}",
                relevance_score=80.0,
                bullets=[
                    "Designed service architecture using FastAPI and deterministic scoring.",
                    "Improved retrieval quality by validating evidence-backed outputs.",
                ],
                evidence_sources=[_evidence()],
            )
            for idx in range(1, 5)
        ],
        skills=_skills_section(),
        education=[
            ResumeEducationEntry(
                institution="Georgia State University",
                location="Atlanta, Georgia",
                degree="Bachelor of Science in Computer Science",
                dates="2014 - 2018",
                evidence_sources=[_evidence()],
            )
        ],
        ats_report=AtsKeywordCoverageReport(
            required_keyword_coverage_percent=85.0,
            preferred_keyword_coverage_percent=60.0,
        ),
        validation_result=ResumeValidationResult(is_valid=True),
        source_trace=[_evidence()],
    )


def test_valid_resume_content_passes() -> None:
    content = _resume()
    assert len(content.projects) == 4


def test_resume_with_five_projects_fails() -> None:
    with pytest.raises(ValidationError):
        content = _resume()
        content.projects.append(content.projects[0])
        ResumeContent.model_validate(content.model_dump())


def test_project_bullet_count_must_be_exactly_two() -> None:
    with pytest.raises(ValidationError):
        content = _resume()
        content.projects[0].bullets = ["Only one bullet"]
        ResumeContent.model_validate(content.model_dump())

    with pytest.raises(ValidationError):
        content = _resume()
        content.projects[0].bullets.append("Third bullet")
        ResumeContent.model_validate(content.model_dump())


def test_research_assistant_bullet_count_rule() -> None:
    with pytest.raises(ValidationError):
        content = _resume(experience_title="Research Assistant")
        content.experience[0].bullets = ["One", "Two"]
        ResumeContent.model_validate(content.model_dump())


def test_non_research_role_bullet_count_rule() -> None:
    with pytest.raises(ValidationError):
        content = _resume(experience_title="Software Engineer")
        content.experience[0].bullets = ["One", "Two", "Three"]
        ResumeContent.model_validate(content.model_dump())


def test_missing_canonical_skill_category_fails() -> None:
    with pytest.raises(ValidationError):
        ResumeSkillsSection(
            categories={
                "Agentic AI & LLM Orchestration": ["RAG"],
                "ML & Deep Learning": ["PyTorch"],
                "Cloud & Deployment": ["Docker"],
                "Data Engineering & Databases": ["PostgreSQL"],
                "MLOps & Observability": ["MLflow"],
            }
        )


def test_schema_files_are_valid_json() -> None:
    exported = export_resume_schemas()
    assert set(exported.keys()) == {
        "resume_content.schema.json",
        "resume_validation.schema.json",
        "ats_report.schema.json",
    }
    for path in exported.values():
        payload = json.loads(path.read_text(encoding="utf-8"))
        assert isinstance(payload, dict)