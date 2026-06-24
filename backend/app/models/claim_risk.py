from pydantic import BaseModel, ConfigDict, Field

from app.models.resume import ResumeEvidenceSource

CLAIM_RISK_LEVELS = ("low", "medium", "high")
CLAIM_RISK_LEVEL_PATTERN = "^(" + "|".join(CLAIM_RISK_LEVELS) + ")$"

CLAIM_ARTIFACT_TYPES = (
    "resume_bullet",
    "project_bullet",
    "experience_bullet",
    "cover_letter_paragraph",
    "email_claim",
    "strategy_claim",
    "user_json_edit",
    "skill_item",
)

CLAIM_ARTIFACT_TYPE_PATTERN = "^(" + "|".join(CLAIM_ARTIFACT_TYPES) + ")$"


class ClaimRisk(BaseModel):
    claim_text: str = Field(min_length=1)
    risk_level: str = Field(pattern=CLAIM_RISK_LEVEL_PATTERN)
    reason: str = Field(min_length=1)
    recommended_fix: str | None = None
    evidence_sources: list[ResumeEvidenceSource] = Field(default_factory=list)
    source_field: str | None = None
    artifact_type: str = Field(pattern=CLAIM_ARTIFACT_TYPE_PATTERN)
    chat_id: str | None = None

    model_config = ConfigDict(extra="forbid")


class ClaimRiskReport(BaseModel):
    chat_id: str | None = None
    artifact_type: str | None = None
    total_claims: int = Field(default=0, ge=0)
    high_risk_count: int = Field(default=0, ge=0)
    medium_risk_count: int = Field(default=0, ge=0)
    low_risk_count: int = Field(default=0, ge=0)
    claim_risks: list[ClaimRisk] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)

    model_config = ConfigDict(extra="forbid")
