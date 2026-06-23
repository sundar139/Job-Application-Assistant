from pydantic import BaseModel, ConfigDict, Field

from app.models.experience import ExperienceRoleExtraction
from app.models.jd import JDExtraction
from app.models.profile import ProfileExtraction
from app.models.project import ProjectExtraction


class ExtractionInput(BaseModel):
    text: str | None = None
    document_id: str | None = None

    model_config = ConfigDict(extra="forbid")


class CombinedExtractionPayload(BaseModel):
    job_description: JDExtraction | None = None
    profile: ProfileExtraction | None = None
    projects: list[ProjectExtraction] = Field(default_factory=list)
    experience: list[ExperienceRoleExtraction] = Field(default_factory=list)

    model_config = ConfigDict(extra="forbid")
