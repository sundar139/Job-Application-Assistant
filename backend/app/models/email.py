import re
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.models.resume import ResumeEvidenceSource

EMAIL_TYPES = (
    "application_submission",
    "recruiter_follow_up",
    "networking",
    "referral_request",
    "alumni_outreach",
    "hiring_manager_outreach",
    "interview_thank_you",
    "application_status_follow_up",
)

EMAIL_TYPE_PATTERN = "^(" + "|".join(EMAIL_TYPES) + ")$"

# Email types that imply the user is actively applying to / pursuing a role.
APPLY_ORIENTED_EMAIL_TYPES = (
    "application_submission",
    "referral_request",
)

VALIDATION_CHECK_STATUS = "^(pass|fail|warning)$"
VALIDATION_RISK_LEVEL = "^(low|medium|high)$"

SUBJECT_MAX_LENGTH = 50
BODY_MIN_WORDS = 100
BODY_MAX_WORDS = 300

_PLACEHOLDER_PATTERN = re.compile(r"^\[.+\]$")


def count_words(text: str) -> int:
    return len([token for token in text.split() if token.strip()])


class EmailValidationCheck(BaseModel):
    check_id: str = Field(min_length=1)
    status: str = Field(pattern=VALIDATION_CHECK_STATUS)
    risk_level: str = Field(pattern=VALIDATION_RISK_LEVEL)
    message: str = Field(min_length=1)

    model_config = ConfigDict(extra="forbid")


class EmailValidationResult(BaseModel):
    is_valid: bool
    checks: list[EmailValidationCheck] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)

    model_config = ConfigDict(extra="forbid")


class EmailContent(BaseModel):
    email_type: str = Field(pattern=EMAIL_TYPE_PATTERN)
    subject: str = Field(min_length=1)
    greeting: str = Field(min_length=1)
    body: str = Field(min_length=1)
    closing: str = Field(min_length=1)
    placeholders: list[str] = Field(default_factory=list)
    company_name: str = Field(min_length=1)
    job_title: str = Field(min_length=1)
    selected_project_names: list[str] = Field(default_factory=list)
    evidence_sources: list[ResumeEvidenceSource] = Field(default_factory=list)
    validation_result: EmailValidationResult
    word_count: int = Field(ge=0)
    generated_at: datetime | None = None
    chat_id: str | None = None
    fit_report_id: str | None = None
    resume_content_id: str | None = None
    cover_letter_content_id: str | None = None

    model_config = ConfigDict(extra="forbid")

    @model_validator(mode="after")
    def validate_structure(self) -> "EmailContent":
        if len(self.subject) > SUBJECT_MAX_LENGTH:
            raise ValueError(
                f"Email subject must be {SUBJECT_MAX_LENGTH} characters or fewer"
            )

        if not self.greeting.strip():
            raise ValueError("Email greeting must be present")

        if not self.closing.strip():
            raise ValueError("Email closing must be present")

        actual_words = count_words(self.body)
        if actual_words != self.word_count:
            raise ValueError("word_count must match the number of words in the body")

        if actual_words < BODY_MIN_WORDS or actual_words > BODY_MAX_WORDS:
            raise ValueError(
                f"Email body must contain between {BODY_MIN_WORDS} and "
                f"{BODY_MAX_WORDS} words"
            )

        for placeholder in self.placeholders:
            if not _PLACEHOLDER_PATTERN.match(placeholder.strip()):
                raise ValueError(
                    "Placeholder fields must use bracket format, e.g. [Recruiter Name]"
                )

        return self


class EmailGenerationRequest(BaseModel):
    chat_id: str | None = None
    email_types: list[str] = Field(default_factory=list)
    fit_report_id: str | None = None
    resume_content_id: str | None = None
    cover_letter_content_id: str | None = None

    model_config = ConfigDict(extra="forbid")


class EmailGenerationResponse(BaseModel):
    blocked: bool = False
    reason: str | None = None
    emails: list[EmailContent] = Field(default_factory=list)
    blocked_email_types: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)

    model_config = ConfigDict(extra="forbid")
