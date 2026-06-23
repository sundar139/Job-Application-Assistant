from pydantic import BaseModel, ConfigDict, Field


class EvidenceItem(BaseModel):
    source_document_id: str | None = None
    source_filename: str | None = None
    source_kind: str | None = None
    field_name: str = Field(min_length=1)
    extracted_value: str = Field(min_length=1)
    evidence_text: str = Field(min_length=1)
    character_start: int | None = Field(default=None, ge=0)
    character_end: int | None = Field(default=None, ge=0)

    model_config = ConfigDict(extra="forbid")