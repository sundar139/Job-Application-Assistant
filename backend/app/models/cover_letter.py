from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.models.experience import ExperienceRoleExtraction
from app.models.fit import FitReport
from app.models.jd import JDExtraction
from app.models.profile import ProfileExtraction
from app.models.project import ProjectExtraction
from app.models.resume import ResumeContent, ResumeEvidenceSource

VALIDATION_CHECK_STATUS = "^(pass|fail|warning|deferred_until_rendering)$"
VALIDATION_RISK_LEVEL = "^(low|medium|high)$"


class CoverLetterRecipient(BaseModel):
    hiring_manager_name: str | None = None
    company_name: str = Field(min_length=1)
    company_address: str | None = None
    role_title: str = Field(min_length=1)

    model_config = ConfigDict(extra="forbid")


class CoverLetterValidationCheck(BaseModel):
    check_id: str = Field(min_length=1)
    status: str = Field(pattern=VALIDATION_CHECK_STATUS)
    risk_level: str = Field(pattern=VALIDATION_RISK_LEVEL)
    message: str = Field(min_length=1)

    model_config = ConfigDict(extra="forbid")


class CoverLetterValidationResult(BaseModel):
    is_valid: bool
    checks: list[CoverLetterValidationCheck] = Field(default_factory=list)

    model_config = ConfigDict(extra="forbid")


class CoverLetterContent(BaseModel):
    date: str = Field(min_length=1)
    recipient: CoverLetterRecipient
    opening_paragraph: str = Field(min_length=1)
    project_alignment_paragraph: str = Field(min_length=1)
    experience_alignment_paragraph: str = Field(min_length=1)
    closing_paragraph: str = Field(min_length=1)
    selected_project_names: list[str] = Field(default_factory=list)
    evidence_sources: list[ResumeEvidenceSource] = Field(default_factory=list)
    validation_result: CoverLetterValidationResult
    fit_report_id: str | None = None
    resume_content_id: str | None = None
    chat_id: str | None = None
    generated_at: datetime | None = None

    model_config = ConfigDict(extra="forbid")

    @model_validator(mode="after")
    def validate_structure(self) -> "CoverLetterContent":
        if len(self.selected_project_names) != 4:
            raise ValueError("Cover letter must include exactly 4 selected projects")

        if len({item.strip().lower() for item in self.selected_project_names}) != 4:
            raise ValueError("Selected project names must be unique")

        for paragraph in (
            self.opening_paragraph,
            self.project_alignment_paragraph,
            self.experience_alignment_paragraph,
            self.closing_paragraph,
        ):
            if not paragraph.strip():
                raise ValueError("Cover letter paragraphs must be non-empty")

        return self


class CoverLetterGenerationRequest(BaseModel):
    chat_id: str | None = None
    fit_report: FitReport
    job_description: JDExtraction
    resume_content: ResumeContent
    profile: ProfileExtraction
    projects: list[ProjectExtraction] = Field(default_factory=list)
    experience: list[ExperienceRoleExtraction] = Field(default_factory=list)

    model_config = ConfigDict(extra="forbid")


class CoverLetterGenerationResponse(BaseModel):
    blocked: bool = False
    reason: str | None = None
    cover_letter_content: CoverLetterContent | None = None
    validation_result: CoverLetterValidationResult | None = None

    model_config = ConfigDict(extra="forbid")
