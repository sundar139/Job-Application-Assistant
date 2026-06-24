from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.email import EmailContent
from app.models.experience import ExperienceRoleExtraction
from app.models.fit import FitReport
from app.models.jd import JDExtraction
from app.models.networking import NetworkingStrategy
from app.models.profile import ProfileExtraction
from app.models.project import ProjectExtraction
from app.models.resume import ResumeContent, ResumeEvidenceSource

APPLICATION_RECOMMENDATIONS = (
    "do_not_apply_upskill_first",
    "selective_application",
    "apply",
    "apply_with_networking",
)

APPLICATION_RECOMMENDATION_PATTERN = "^(" + "|".join(APPLICATION_RECOMMENDATIONS) + ")$"


class ApplicationStrategy(BaseModel):
    fit_summary: str = Field(min_length=1)
    application_recommendation: str = Field(pattern=APPLICATION_RECOMMENDATION_PATTERN)
    positioning_statement: str = Field(min_length=1)
    strengths_to_emphasize: list[str] = Field(default_factory=list)
    risks_and_gaps: list[str] = Field(default_factory=list)
    submission_plan: list[str] = Field(default_factory=list)
    follow_up_plan: list[str] = Field(default_factory=list)
    networking_plan_summary: str = Field(min_length=1)
    materials_checklist: list[str] = Field(default_factory=list)
    timeline: str = Field(min_length=1)
    warnings: list[str] = Field(default_factory=list)
    evidence_sources: list[ResumeEvidenceSource] = Field(default_factory=list)

    model_config = ConfigDict(extra="forbid")


class InterviewPrep(BaseModel):
    likely_screening_questions: list[str] = Field(default_factory=list)
    technical_questions: list[str] = Field(default_factory=list)
    behavioral_questions: list[str] = Field(default_factory=list)
    project_deep_dive_questions: list[str] = Field(default_factory=list)
    company_role_questions: list[str] = Field(default_factory=list)
    answer_talking_points: list[str] = Field(default_factory=list)
    risk_questions: list[str] = Field(default_factory=list)
    questions_to_ask_interviewer: list[str] = Field(default_factory=list)
    preparation_checklist: list[str] = Field(default_factory=list)

    model_config = ConfigDict(extra="forbid")


class StrategyPackage(BaseModel):
    chat_id: str | None = None
    company_name: str = Field(min_length=1)
    job_title: str = Field(min_length=1)
    overall_score: float = Field(ge=0.0, le=100.0)
    score_band: str = Field(pattern="^(low_fit|borderline_fit|good_fit|strong_fit)$")
    selected_project_names: list[str] = Field(default_factory=list)
    application_strategy: ApplicationStrategy
    interview_prep: InterviewPrep
    emails: list[EmailContent] = Field(default_factory=list)
    networking_strategy: NetworkingStrategy
    warnings: list[str] = Field(default_factory=list)
    fit_report_id: str | None = None
    resume_content_id: str | None = None
    cover_letter_content_id: str | None = None
    generated_at: datetime | None = None

    model_config = ConfigDict(extra="forbid")


class StrategyGenerationRequest(BaseModel):
    chat_id: str | None = None
    fit_report: FitReport
    job_description: JDExtraction
    resume_content: ResumeContent | None = None
    cover_letter_content_id: str | None = None
    profile: ProfileExtraction
    projects: list[ProjectExtraction] = Field(default_factory=list)
    experience: list[ExperienceRoleExtraction] = Field(default_factory=list)

    model_config = ConfigDict(extra="forbid")


class StrategyGenerationResponse(BaseModel):
    blocked: bool = False
    reason: str | None = None
    strategy_package: StrategyPackage | None = None
    warnings: list[str] = Field(default_factory=list)

    model_config = ConfigDict(extra="forbid")
