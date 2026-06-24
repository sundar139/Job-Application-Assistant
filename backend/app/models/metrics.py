from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

METRIC_STAGES = (
    "document_upload",
    "structured_extraction",
    "fit_analysis",
    "resume_generation",
    "cover_letter_generation",
    "latex_rendering",
    "strategy_generation",
    "networking_generation",
    "user_json_edit",
    "validation_run",
    "full_application_package",
)

METRIC_STAGE_PATTERN = "^(" + "|".join(METRIC_STAGES) + ")$"

METRIC_STATUSES = (
    "success",
    "warning",
    "failed",
    "blocked",
    "skipped",
)

METRIC_STATUS_PATTERN = "^(" + "|".join(METRIC_STATUSES) + ")$"


class EvaluationMetric(BaseModel):
    id: str | None = None
    chat_id: str | None = None
    application_id: str | None = None
    stage: str = Field(pattern=METRIC_STAGE_PATTERN)
    metric_name: str = Field(min_length=1)
    metric_value: float | None = None
    metric_unit: str = Field(min_length=1)
    status: str = Field(pattern=METRIC_STATUS_PATTERN)
    duration_ms: float | None = Field(default=None, ge=0.0)
    warning_count: int = Field(default=0, ge=0)
    unsupported_claim_count: int = Field(default=0, ge=0)
    validation_error_count: int = Field(default=0, ge=0)
    payload_json: str | None = None
    created_at: datetime | None = None

    model_config = ConfigDict(extra="forbid")


class MetricSummary(BaseModel):
    metric_name: str = Field(min_length=1)
    stage: str | None = None
    count: int = Field(ge=0)
    value: float | None = None
    unit: str = Field(min_length=1)
    success_count: int = Field(default=0, ge=0)
    warning_count: int = Field(default=0, ge=0)
    failed_count: int = Field(default=0, ge=0)
    warnings: list[str] = Field(default_factory=list)

    model_config = ConfigDict(extra="forbid")


QUALITY_METRIC_NAMES = (
    "jd_parsing_accuracy",
    "profile_extraction_accuracy",
    "fit_score_consistency",
    "unsupported_claim_rate",
    "hallucination_rate",
    "resume_compile_success_rate",
    "cover_letter_compile_success_rate",
    "one_page_success_rate",
    "ats_keyword_coverage",
    "project_selection_relevance",
    "user_edit_rate",
    "time_to_generate_application_package",
    "validation_warning_frequency",
    "latex_compile_error_frequency",
    "cross_document_consistency_score",
)


class QualityMetric(BaseModel):
    name: str = Field(min_length=1)
    value: float | None = None
    unit: str = Field(min_length=1)
    sample_size: int = Field(default=0, ge=0)
    available: bool = True
    warning: str | None = None

    model_config = ConfigDict(extra="forbid")


class QualityMetricSet(BaseModel):
    jd_parsing_accuracy: QualityMetric
    profile_extraction_accuracy: QualityMetric
    fit_score_consistency: QualityMetric
    unsupported_claim_rate: QualityMetric
    hallucination_rate: QualityMetric
    resume_compile_success_rate: QualityMetric
    cover_letter_compile_success_rate: QualityMetric
    one_page_success_rate: QualityMetric
    ats_keyword_coverage: QualityMetric
    project_selection_relevance: QualityMetric
    user_edit_rate: QualityMetric
    time_to_generate_application_package: QualityMetric
    validation_warning_frequency: QualityMetric
    latex_compile_error_frequency: QualityMetric
    cross_document_consistency_score: QualityMetric

    model_config = ConfigDict(extra="forbid")

    def as_list(self) -> list[QualityMetric]:
        return [getattr(self, name) for name in QUALITY_METRIC_NAMES]


# Default unit for each quality metric.
QUALITY_METRIC_UNITS: dict[str, str] = {
    "jd_parsing_accuracy": "percent",
    "profile_extraction_accuracy": "percent",
    "fit_score_consistency": "percent",
    "unsupported_claim_rate": "percent",
    "hallucination_rate": "percent",
    "resume_compile_success_rate": "percent",
    "cover_letter_compile_success_rate": "percent",
    "one_page_success_rate": "percent",
    "ats_keyword_coverage": "percent",
    "project_selection_relevance": "score",
    "user_edit_rate": "ratio",
    "time_to_generate_application_package": "ms",
    "validation_warning_frequency": "count_per_run",
    "latex_compile_error_frequency": "ratio",
    "cross_document_consistency_score": "score",
}


def empty_quality_metric_set(warning: str = "Not enough data") -> "QualityMetricSet":
    fields = {
        name: QualityMetric(
            name=name,
            value=None,
            unit=QUALITY_METRIC_UNITS[name],
            sample_size=0,
            available=False,
            warning=warning,
        )
        for name in QUALITY_METRIC_NAMES
    }
    return QualityMetricSet(**fields)
