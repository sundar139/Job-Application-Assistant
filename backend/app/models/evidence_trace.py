from pydantic import BaseModel, ConfigDict, Field

EVIDENCE_ARTIFACT_TYPES = (
    "resume_bullet",
    "project_bullet",
    "experience_bullet",
    "cover_letter_paragraph",
    "email_claim",
    "strategy_claim",
    "selected_project",
    "skill_item",
)

EVIDENCE_ARTIFACT_TYPE_PATTERN = "^(" + "|".join(EVIDENCE_ARTIFACT_TYPES) + ")$"

CLAIM_RISK_LEVEL_PATTERN = "^(low|medium|high)$"

# Cap evidence excerpts so full source documents are never exposed.
MAX_EVIDENCE_EXCERPT_CHARS = 400


class EvidenceTraceSource(BaseModel):
    source_filename: str | None = None
    source_kind: str | None = None
    source_section: str | None = None
    evidence_text: str = Field(min_length=1, max_length=MAX_EVIDENCE_EXCERPT_CHARS)
    character_start: int | None = Field(default=None, ge=0)
    character_end: int | None = Field(default=None, ge=0)

    model_config = ConfigDict(extra="forbid")


class EvidenceTrace(BaseModel):
    artifact_id: str | None = None
    chat_id: str | None = None
    artifact_type: str = Field(pattern=EVIDENCE_ARTIFACT_TYPE_PATTERN)
    field_path: str = Field(min_length=1)
    generated_text: str = Field(min_length=1)
    sources: list[EvidenceTraceSource] = Field(default_factory=list)
    risk_level: str | None = Field(default=None, pattern=CLAIM_RISK_LEVEL_PATTERN)
    warning: str | None = None

    model_config = ConfigDict(extra="forbid")


class EvidenceTraceReport(BaseModel):
    chat_id: str | None = None
    artifact_id: str | None = None
    traces: list[EvidenceTrace] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)

    model_config = ConfigDict(extra="forbid")
