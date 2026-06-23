from pydantic import BaseModel, ConfigDict, Field

from app.models.structured_common import EvidenceItem


class JDExtraction(BaseModel):
    company_name: str | None = None
    job_title: str | None = None
    location: str | None = None
    work_mode: str | None = None
    salary_range: str | None = None
    employment_type: str | None = None
    seniority_level: str | None = None
    required_skills: list[str] = Field(default_factory=list)
    preferred_skills: list[str] = Field(default_factory=list)
    required_tools: list[str] = Field(default_factory=list)
    preferred_tools: list[str] = Field(default_factory=list)
    degree_requirements: list[str] = Field(default_factory=list)
    certification_requirements: list[str] = Field(default_factory=list)
    domain_requirements: list[str] = Field(default_factory=list)
    years_of_experience: str | None = None
    responsibilities: list[str] = Field(default_factory=list)
    work_authorization_constraints: str | None = None
    travel_requirements: str | None = None
    soft_skills: list[str] = Field(default_factory=list)
    leadership_requirements: list[str] = Field(default_factory=list)
    ats_keywords: list[str] = Field(default_factory=list)
    evidence: list[EvidenceItem] = Field(default_factory=list)

    model_config = ConfigDict(extra="forbid")
