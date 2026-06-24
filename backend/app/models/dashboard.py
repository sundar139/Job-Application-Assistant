from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.claim_risk import ClaimRisk
from app.models.evidence_trace import EvidenceTrace
from app.models.metrics import (
    METRIC_STAGE_PATTERN,
    METRIC_STATUS_PATTERN,
    MetricSummary,
    QualityMetricSet,
)


class DashboardFilter(BaseModel):
    date_from: datetime | None = None
    date_to: datetime | None = None
    company: str | None = None
    job_title: str | None = None
    score_band: str | None = Field(
        default=None, pattern="^(low_fit|borderline_fit|good_fit|strong_fit)$"
    )
    status: str | None = Field(default=None, pattern=METRIC_STATUS_PATTERN)
    stage: str | None = Field(default=None, pattern=METRIC_STAGE_PATTERN)

    model_config = ConfigDict(extra="forbid")


class RegressionLogEntry(BaseModel):
    title: str | None = None
    mistake: str | None = None
    root_cause: str | None = None
    fix: str | None = None
    regression: str | None = None
    lesson: str | None = None
    prevention: str | None = None
    is_complete: bool = False

    model_config = ConfigDict(extra="forbid")


class RegressionLogSummary(BaseModel):
    total_entries: int = Field(default=0, ge=0)
    complete_entries: int = Field(default=0, ge=0)
    entries: list[RegressionLogEntry] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)

    model_config = ConfigDict(extra="forbid")


class ScoreBandCount(BaseModel):
    score_band: str = Field(min_length=1)
    count: int = Field(ge=0)

    model_config = ConfigDict(extra="forbid")


class ApplicationHistoryItem(BaseModel):
    chat_id: str
    company: str | None = None
    job_title: str | None = None
    status: str | None = None
    overall_score: float | None = None
    score_band: str | None = None
    generated_artifact_count: int = Field(default=0, ge=0)
    created_at: datetime | None = None

    model_config = ConfigDict(extra="forbid")


class ApplicationHistory(BaseModel):
    total_chats: int = Field(default=0, ge=0)
    total_applications: int = Field(default=0, ge=0)
    status_counts: dict[str, int] = Field(default_factory=dict)
    score_band_counts: list[ScoreBandCount] = Field(default_factory=list)
    items: list[ApplicationHistoryItem] = Field(default_factory=list)

    model_config = ConfigDict(extra="forbid")


class DashboardSnapshot(BaseModel):
    generated_at: datetime
    filters: DashboardFilter = Field(default_factory=DashboardFilter)
    metric_summaries: list[MetricSummary] = Field(default_factory=list)
    quality_metrics: QualityMetricSet
    claim_risks: list[ClaimRisk] = Field(default_factory=list)
    evidence_traces: list[EvidenceTrace] = Field(default_factory=list)
    application_history: ApplicationHistory = Field(default_factory=ApplicationHistory)
    regression_log_summary: RegressionLogSummary = Field(default_factory=RegressionLogSummary)
    warnings: list[str] = Field(default_factory=list)

    model_config = ConfigDict(extra="forbid")
