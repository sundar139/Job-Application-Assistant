from app.models.jd import JDExtraction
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
from app.services.resume.ats_scorer import score_ats_keyword_coverage


def _resume_content() -> ResumeContent:
    evidence = ResumeEvidenceSource(
        source_kind="projects",
        field_name="tech_stack",
        source_value="Python",
    )
    return ResumeContent(
        header=ResumeHeader(full_name="Alex Rivera", email="alex@example.com"),
        experience=[
            ResumeExperienceEntry(
                title="Machine Learning Engineer",
                company="Meridian Labs",
                location="Atlanta, Georgia",
                dates="2021-Present",
                bullets=[
                    "Led deployment of RAG APIs using FastAPI, achieving 32% reduction.",
                    "Led model-serving improvements using Docker, delivering validated results.",
                ],
                evidence_sources=[evidence],
            )
        ],
        projects=[
            ResumeProjectEntry(
                name=f"Project {idx}",
                tech_stack=["Python", "FastAPI"],
                github_url=f"https://github.com/example/project-{idx}",
                relevance_score=80.0,
                bullets=[
                    (
                        "Built deterministic retrieval services using FastAPI, "
                        "achieving 18% precision."
                    ),
                    "Built source-grounded validation using Python, delivering validated results.",
                ],
                evidence_sources=[evidence],
            )
            for idx in range(1, 5)
        ],
        skills=ResumeSkillsSection(
            categories={
                "Agentic AI & LLM Orchestration": ["RAG"],
                "ML & Deep Learning": ["Machine Learning"],
                "Cloud & Deployment": ["Docker"],
                "Data Engineering & Databases": ["PostgreSQL"],
                "MLOps & Observability": ["MLflow"],
                "Programming & Tools": ["Python", "FastAPI"],
            }
        ),
        education=[
            ResumeEducationEntry(
                institution="Georgia State University",
                location="Atlanta, Georgia",
                degree="BSc Computer Science",
                dates="2014-2018",
                evidence_sources=[evidence],
            )
        ],
        ats_report=AtsKeywordCoverageReport(
            required_keyword_coverage_percent=0.0,
            preferred_keyword_coverage_percent=0.0,
        ),
        validation_result=ResumeValidationResult(is_valid=True),
        source_trace=[evidence],
    )


def test_high_fit_fixture_like_coverage_meets_target() -> None:
    jd = JDExtraction(
        required_skills=["Python", "RAG"],
        required_tools=["FastAPI"],
        preferred_skills=["LangChain"],
    )
    report = score_ats_keyword_coverage(
        jd=jd,
        source_supported_skills=["Python", "RAG", "FastAPI", "LangChain"],
        resume_content=_resume_content(),
    )
    assert report.required_keyword_coverage_percent >= 80.0


def test_unsupported_skill_is_not_injected() -> None:
    jd = JDExtraction(required_skills=["Kubernetes"], required_tools=[])
    report = score_ats_keyword_coverage(
        jd=jd,
        source_supported_skills=["Python", "RAG"],
        resume_content=_resume_content(),
    )
    assert "Kubernetes" in report.unsupported_required_keywords
    assert "Kubernetes" not in report.supported_required_keywords


def test_missing_supported_required_skill_includes_warning() -> None:
    jd = JDExtraction(required_skills=["LangChain"], required_tools=[])
    report = score_ats_keyword_coverage(
        jd=jd,
        source_supported_skills=["LangChain"],
        resume_content=_resume_content(),
    )
    assert "LangChain" in report.missing_supported_required_keywords
    assert any("Missing source-supported required keywords" in item for item in report.warnings)


def test_coverage_is_deterministic() -> None:
    jd = JDExtraction(required_skills=["Python", "RAG"], required_tools=["FastAPI"])
    first = score_ats_keyword_coverage(
        jd=jd,
        source_supported_skills=["Python", "RAG", "FastAPI"],
        resume_content=_resume_content(),
    )
    second = score_ats_keyword_coverage(
        jd=jd,
        source_supported_skills=["Python", "RAG", "FastAPI"],
        resume_content=_resume_content(),
    )
    assert first.model_dump() == second.model_dump()
