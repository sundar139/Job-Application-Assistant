from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.models.experience import ExperienceRoleExtraction
from app.models.jd import JDExtraction
from app.models.profile import ProfileExtraction
from app.models.project import ProjectExtraction


def score_band_for(score: float) -> str:
    if score < 60.0:
        return "low_fit"
    if score < 75.0:
        return "borderline_fit"
    if score < 85.0:
        return "good_fit"
    return "strong_fit"


def recommendation_for(score: float) -> str:
    if score < 60.0:
        return "upskill_first"
    if score < 75.0:
        return "selective_application"
    if score < 85.0:
        return "apply"
    return "apply_with_networking"


class MatchEvidence(BaseModel):
    field_name: str = Field(min_length=1)
    source_value: str = Field(min_length=1)
    matched_value: str | None = None
    source_kind: str | None = None
    source_document_id: str | None = None
    source_filename: str | None = None

    model_config = ConfigDict(extra="forbid")


class MatchedItem(BaseModel):
    item: str = Field(min_length=1)
    evidence: list[MatchEvidence] = Field(default_factory=list)

    model_config = ConfigDict(extra="forbid")


class MissingItem(BaseModel):
    item: str = Field(min_length=1)
    reason: str = Field(min_length=1)

    model_config = ConfigDict(extra="forbid")


class DimensionScore(BaseModel):
    name: str = Field(min_length=1)
    weight: float = Field(ge=0.0, le=100.0)
    raw_score: float = Field(ge=0.0, le=100.0)
    weighted_score: float = Field(ge=0.0, le=100.0)
    matched_items: list[MatchedItem] = Field(default_factory=list)
    missing_items: list[MissingItem] = Field(default_factory=list)
    explanation: str = Field(min_length=1)

    model_config = ConfigDict(extra="forbid")


class ProjectRelevanceScore(BaseModel):
    project_name: str = Field(min_length=1)
    github_url: str | None = None
    overall_score: float = Field(ge=0.0, le=100.0)
    tool_skill_overlap_score: float = Field(ge=0.0, le=100.0)
    responsibility_overlap_score: float = Field(ge=0.0, le=100.0)
    domain_similarity_score: float = Field(ge=0.0, le=100.0)
    scale_complexity_score: float = Field(ge=0.0, le=100.0)
    measurable_impact_score: float = Field(ge=0.0, le=100.0)
    matched_skills: list[str] = Field(default_factory=list)
    matched_responsibilities: list[str] = Field(default_factory=list)
    matched_domains: list[str] = Field(default_factory=list)
    evidence: list[MatchEvidence] = Field(default_factory=list)
    ranking_reason: str = Field(min_length=1)
    warnings: list[str] = Field(default_factory=list)

    model_config = ConfigDict(extra="forbid")


class LowFitActionPlan(BaseModel):
    category: str = Field(min_length=1)
    actions: list[str] = Field(default_factory=list)
    timeline: str | None = None

    model_config = ConfigDict(extra="forbid")


class GapAnalysis(BaseModel):
    critical_gaps: list[str] = Field(default_factory=list)
    grouped_gaps: dict[str, list[str]] = Field(default_factory=dict)
    timeline_estimate: str | None = None

    model_config = ConfigDict(extra="forbid")


class RecommendationDecision(BaseModel):
    score_band: str = Field(pattern="^(low_fit|borderline_fit|good_fit|strong_fit)$")
    recommendation: str = Field(
        pattern="^(upskill_first|selective_application|apply|apply_with_networking)$"
    )
    resume_generation_allowed: bool
    cover_letter_generation_allowed: bool
    risk_notes: list[str] = Field(default_factory=list)

    model_config = ConfigDict(extra="forbid")


class FitReport(BaseModel):
    id: str | None = None
    chat_id: str | None = None
    overall_score: float = Field(ge=0.0, le=100.0)
    score_band: str = Field(pattern="^(low_fit|borderline_fit|good_fit|strong_fit)$")
    recommendation: str = Field(
        pattern="^(upskill_first|selective_application|apply|apply_with_networking)$"
    )
    resume_generation_allowed: bool
    cover_letter_generation_allowed: bool
    dimension_scores: list[DimensionScore] = Field(default_factory=list)
    strengths: list[str] = Field(default_factory=list)
    critical_gaps: list[str] = Field(default_factory=list)
    reality_check: str = Field(min_length=1)
    action_plan: list[str] = Field(default_factory=list)
    timeline_estimate: str | None = None
    project_relevance_scores: list[ProjectRelevanceScore] = Field(default_factory=list)
    top_project_candidates: list[ProjectRelevanceScore] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    evidence: list[MatchEvidence] = Field(default_factory=list)

    model_config = ConfigDict(extra="forbid")

    @model_validator(mode="after")
    def validate_internal_consistency(self) -> "FitReport":
        weights_sum = sum(item.weight for item in self.dimension_scores)
        if self.dimension_scores and abs(weights_sum - 100.0) > 0.01:
            raise ValueError("Dimension weights must sum to 100")

        weighted_sum = sum(item.weighted_score for item in self.dimension_scores)
        if self.dimension_scores and abs(weighted_sum - self.overall_score) > 0.2:
            raise ValueError("Weighted score sum must match overall score")

        expected_band = score_band_for(self.overall_score)
        if self.score_band != expected_band:
            raise ValueError("score_band does not match score threshold")

        expected_recommendation = recommendation_for(self.overall_score)
        if self.recommendation != expected_recommendation:
            raise ValueError("recommendation does not match score threshold")

        if self.overall_score < 60.0:
            if self.resume_generation_allowed or self.cover_letter_generation_allowed:
                raise ValueError("Low fit must block resume and cover letter generation")

        if self.overall_score >= 60.0 and len(self.project_relevance_scores) >= 4:
            if len(self.top_project_candidates) != 4:
                raise ValueError(
                    "Top project candidates must contain exactly 4 when fit is allowed"
                )

        return self


class FitAnalysisRequest(BaseModel):
    chat_id: str | None = None
    job_description: JDExtraction | None = None
    profile: ProfileExtraction | None = None
    projects: list[ProjectExtraction] = Field(default_factory=list)
    experience: list[ExperienceRoleExtraction] = Field(default_factory=list)

    model_config = ConfigDict(extra="forbid")


class FitAnalysisResponse(BaseModel):
    report: FitReport

    model_config = ConfigDict(extra="forbid")
