from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

CONTACT_STATUSES = (
    "to_find",
    "found",
    "contacted",
    "replied",
    "follow_up_due",
    "closed",
)

CONTACT_STATUS_PATTERN = "^(" + "|".join(CONTACT_STATUSES) + ")$"

CONTACT_PRIORITIES = ("high", "medium", "low")
CONTACT_PRIORITY_PATTERN = "^(" + "|".join(CONTACT_PRIORITIES) + ")$"


class LinkedinQuery(BaseModel):
    query: str = Field(min_length=1)
    category: str = Field(min_length=1)
    rationale: str = Field(min_length=1)

    model_config = ConfigDict(extra="forbid")


class NetworkingMessageTemplate(BaseModel):
    template_type: str = Field(min_length=1)
    subject: str | None = None
    body: str = Field(min_length=1)

    model_config = ConfigDict(extra="forbid")


class FollowUpStep(BaseModel):
    timing: str = Field(min_length=1)
    action: str = Field(min_length=1)

    model_config = ConfigDict(extra="forbid")


class NetworkingStrategy(BaseModel):
    company_name: str = Field(min_length=1)
    job_title: str = Field(min_length=1)
    who_to_search_for: list[str] = Field(default_factory=list)
    search_queries: list[LinkedinQuery] = Field(default_factory=list)
    priority_order: list[str] = Field(default_factory=list)
    message_templates: list[NetworkingMessageTemplate] = Field(default_factory=list)
    follow_up_timeline: list[FollowUpStep] = Field(default_factory=list)
    contact_tracking_checklist: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    chat_id: str | None = None
    generated_at: datetime | None = None

    model_config = ConfigDict(extra="forbid")


class Contact(BaseModel):
    id: str | None = None
    chat_id: str | None = None
    name: str | None = None
    company: str = Field(min_length=1)
    role_or_title: str | None = None
    source: str = Field(min_length=1)
    priority: str = Field(pattern=CONTACT_PRIORITY_PATTERN)
    status: str = Field(pattern=CONTACT_STATUS_PATTERN)
    search_query_used: str | None = None
    linkedin_url: str | None = None
    email: str | None = None
    notes: str | None = None
    last_contacted_at: datetime | None = None
    next_follow_up_at: datetime | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None

    model_config = ConfigDict(extra="forbid")


class ContactCreate(BaseModel):
    name: str | None = None
    company: str = Field(min_length=1)
    role_or_title: str | None = None
    source: str = Field(min_length=1)
    priority: str = Field(default="medium", pattern=CONTACT_PRIORITY_PATTERN)
    status: str = Field(default="to_find", pattern=CONTACT_STATUS_PATTERN)
    search_query_used: str | None = None
    linkedin_url: str | None = None
    email: str | None = None
    notes: str | None = None
    next_follow_up_at: datetime | None = None

    model_config = ConfigDict(extra="forbid")


class ContactUpdate(BaseModel):
    name: str | None = None
    company: str | None = Field(default=None, min_length=1)
    role_or_title: str | None = None
    source: str | None = Field(default=None, min_length=1)
    priority: str | None = Field(default=None, pattern=CONTACT_PRIORITY_PATTERN)
    status: str | None = Field(default=None, pattern=CONTACT_STATUS_PATTERN)
    search_query_used: str | None = None
    linkedin_url: str | None = None
    email: str | None = None
    notes: str | None = None
    last_contacted_at: datetime | None = None
    next_follow_up_at: datetime | None = None

    model_config = ConfigDict(extra="forbid")


class NetworkingGenerationRequest(BaseModel):
    chat_id: str | None = None
    company_name: str = Field(min_length=1)
    job_title: str = Field(min_length=1)
    role_keywords: list[str] = Field(default_factory=list)
    has_ksu_education: bool = False

    model_config = ConfigDict(extra="forbid")
