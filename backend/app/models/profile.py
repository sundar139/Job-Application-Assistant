from pydantic import BaseModel, ConfigDict, Field

from app.models.structured_common import EvidenceItem


class ProfileContact(BaseModel):
    name: str | None = None
    email: str | None = None
    phone: str | None = None
    location: str | None = None

    model_config = ConfigDict(extra="forbid")


class ProfileEducationEntry(BaseModel):
    degree: str
    institution: str | None = None
    dates: str | None = None
    location: str | None = None
    evidence: list[EvidenceItem] = Field(default_factory=list)

    model_config = ConfigDict(extra="forbid")


class ProfileExperienceEntry(BaseModel):
    title: str
    employer: str
    location: str | None = None
    dates: str
    bullets: list[str] = Field(default_factory=list)
    evidence: list[EvidenceItem] = Field(default_factory=list)

    model_config = ConfigDict(extra="forbid")


class ProfileProjectEntry(BaseModel):
    name: str
    role: str | None = None
    dates: str | None = None
    bullets: list[str] = Field(default_factory=list)
    evidence: list[EvidenceItem] = Field(default_factory=list)

    model_config = ConfigDict(extra="forbid")


class ProfileExtraction(BaseModel):
    contact: ProfileContact = Field(default_factory=ProfileContact)
    education: list[ProfileEducationEntry] = Field(default_factory=list)
    experience_roles: list[ProfileExperienceEntry] = Field(default_factory=list)
    projects: list[ProfileProjectEntry] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list)
    certifications: list[str] = Field(default_factory=list)
    publications: list[str] = Field(default_factory=list)
    links: list[str] = Field(default_factory=list)
    metrics: list[str] = Field(default_factory=list)
    tools: list[str] = Field(default_factory=list)
    domains: list[str] = Field(default_factory=list)
    dates: list[str] = Field(default_factory=list)
    evidence: list[EvidenceItem] = Field(default_factory=list)

    model_config = ConfigDict(extra="forbid")
