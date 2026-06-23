from pydantic import BaseModel, ConfigDict, Field

from app.models.structured_common import EvidenceItem


class ProjectExtraction(BaseModel):
    name: str
    role: str | None = None
    tech_stack: list[str] = Field(default_factory=list)
    github_url: str | None = None
    domain: str | None = None
    metrics: list[str] = Field(default_factory=list)
    dates: str | None = None
    source_descriptions: list[str] = Field(default_factory=list)
    evidence: list[EvidenceItem] = Field(default_factory=list)

    model_config = ConfigDict(extra="forbid")
