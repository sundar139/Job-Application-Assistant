from pydantic import BaseModel, ConfigDict, Field

from app.models.structured_common import EvidenceItem


class ExperienceRoleExtraction(BaseModel):
    title: str
    company: str
    location: str | None = None
    dates: str
    bullets: list[str] = Field(default_factory=list)
    tools: list[str] = Field(default_factory=list)
    metrics: list[str] = Field(default_factory=list)
    evidence: list[EvidenceItem] = Field(default_factory=list)

    model_config = ConfigDict(extra="forbid")
