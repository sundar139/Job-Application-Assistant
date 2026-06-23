from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.models.experience import ExperienceRoleExtraction
from app.models.fit import FitReport
from app.models.jd import JDExtraction
from app.models.profile import ProfileExtraction
from app.models.project import ProjectExtraction

CANONICAL_SKILL_CATEGORIES = [
    "Agentic AI & LLM Orchestration",
    "ML & Deep Learning",
    "Cloud & Deployment",
    "Data Engineering & Databases",
    "MLOps & Observability",
    "Programming & Tools",
]

VALIDATION_CHECK_STATUS = "^(pass|fail|warning|deferred_until_rendering)$"
VALIDATION_RISK_LEVEL = "^(low|medium|high)$"


class ResumeEvidenceSource(BaseModel):
    source_kind: str = Field(min_length=1)
    field_name: str = Field(min_length=1)
    source_value: str = Field(min_length=1)
    source_document_id: str | None = None
    source_filename: str | None = None

    model_config = ConfigDict(extra="forbid")


class ResumeHeader(BaseModel):
    full_name: str = Field(min_length=1)
    email: str = Field(min_length=1)
    linkedin_url: str | None = None
    github_url: str | None = None
    portfolio_url: str | None = None
    publications_url: str | None = None

    model_config = ConfigDict(extra="forbid")


class ResumeExperienceEntry(BaseModel):
    title: str = Field(min_length=1)
    company: str = Field(min_length=1)
    location: str | None = None
    dates: str = Field(min_length=1)
    bullets: list[str] = Field(default_factory=list)
    evidence_sources: list[ResumeEvidenceSource] = Field(default_factory=list)

    model_config = ConfigDict(extra="forbid")


class ResumeProjectEntry(BaseModel):
    name: str = Field(min_length=1)
    tech_stack: list[str] = Field(default_factory=list)
    github_url: str | None = None
    relevance_score: float = Field(ge=0.0, le=100.0)
    bullets: list[str] = Field(default_factory=list)
    evidence_sources: list[ResumeEvidenceSource] = Field(default_factory=list)

    model_config = ConfigDict(extra="forbid")


class ResumeSkillsSection(BaseModel):
    categories: dict[str, list[str]] = Field(default_factory=dict)
    evidence_support: dict[str, list[ResumeEvidenceSource]] = Field(default_factory=dict)

    model_config = ConfigDict(extra="forbid")

    @model_validator(mode="after")
    def validate_canonical_categories(self) -> "ResumeSkillsSection":
        missing = [
            category
            for category in CANONICAL_SKILL_CATEGORIES
            if category not in self.categories
        ]
        if missing:
            raise ValueError(
                "Missing canonical skill categories: " + ", ".join(missing)
            )
        return self


class ResumeEducationEntry(BaseModel):
    institution: str = Field(min_length=1)
    location: str | None = None
    degree: str = Field(min_length=1)
    dates: str = Field(min_length=1)
    evidence_sources: list[ResumeEvidenceSource] = Field(default_factory=list)

    model_config = ConfigDict(extra="forbid")


class ResumeValidationWarning(BaseModel):
    check_id: str = Field(min_length=1)
    status: str = Field(pattern=VALIDATION_CHECK_STATUS)
    risk_level: str = Field(pattern=VALIDATION_RISK_LEVEL)
    message: str = Field(min_length=1)
    claim: str | None = None
    reason: str | None = None
    recommended_fix: str | None = None
    evidence_sources: list[ResumeEvidenceSource] = Field(default_factory=list)

    model_config = ConfigDict(extra="forbid")


class ResumeValidationCheck(BaseModel):
    check_id: str = Field(min_length=1)
    status: str = Field(pattern=VALIDATION_CHECK_STATUS)
    risk_level: str = Field(pattern=VALIDATION_RISK_LEVEL)
    message: str = Field(min_length=1)

    model_config = ConfigDict(extra="forbid")


class ResumeValidationResult(BaseModel):
    is_valid: bool
    checks: list[ResumeValidationCheck] = Field(default_factory=list)
    warnings: list[ResumeValidationWarning] = Field(default_factory=list)

    model_config = ConfigDict(extra="forbid")


class AtsKeywordCoverageReport(BaseModel):
    required_keyword_coverage_percent: float = Field(ge=0.0, le=100.0)
    preferred_keyword_coverage_percent: float = Field(ge=0.0, le=100.0)
    supported_required_keywords: list[str] = Field(default_factory=list)
    missing_supported_required_keywords: list[str] = Field(default_factory=list)
    unsupported_required_keywords: list[str] = Field(default_factory=list)
    matched_locations: dict[str, list[str]] = Field(default_factory=dict)
    warnings: list[str] = Field(default_factory=list)

    model_config = ConfigDict(extra="forbid")


class ResumeContent(BaseModel):
    header: ResumeHeader
    experience: list[ResumeExperienceEntry] = Field(default_factory=list)
    projects: list[ResumeProjectEntry] = Field(default_factory=list)
    skills: ResumeSkillsSection
    education: list[ResumeEducationEntry] = Field(default_factory=list)
    ats_report: AtsKeywordCoverageReport
    validation_result: ResumeValidationResult
    source_trace: list[ResumeEvidenceSource] = Field(default_factory=list)
    fit_report_id: str | None = None
    chat_id: str | None = None
    generated_at: datetime | None = None

    model_config = ConfigDict(extra="forbid")

    @model_validator(mode="after")
    def validate_shape(self) -> "ResumeContent":
        if len(self.projects) != 4:
            raise ValueError("Resume must contain exactly 4 projects")

        for project in self.projects:
            if len(project.bullets) != 2:
                raise ValueError("Each project must contain exactly 2 bullets")
            if isinstance(project.github_url, str) and project.github_url.lower().startswith(
                "https://github.com/example/placeholder"
            ):
                raise ValueError("GitHub URLs must not contain fabricated placeholder links")

        for entry in self.experience:
            is_research_assistant = entry.title.strip().lower() == "research assistant"
            if is_research_assistant and len(entry.bullets) != 3:
                raise ValueError("Research Assistant must contain exactly 3 bullets")
            if not is_research_assistant and len(entry.bullets) != 2:
                raise ValueError(
                    "Non-Research-Assistant roles must contain exactly 2 bullets"
                )

        return self


class ResumeGenerationRequest(BaseModel):
    chat_id: str | None = None
    fit_report: FitReport
    job_description: JDExtraction
    profile: ProfileExtraction
    projects: list[ProjectExtraction] = Field(default_factory=list)
    experience: list[ExperienceRoleExtraction] = Field(default_factory=list)

    model_config = ConfigDict(extra="forbid")


class ResumeGenerationResponse(BaseModel):
    blocked: bool = False
    reason: str | None = None
    resume_content: ResumeContent | None = None
    validation_result: ResumeValidationResult | None = None

    model_config = ConfigDict(extra="forbid")