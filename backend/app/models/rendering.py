from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class RenderWarning(BaseModel):
    code: str = Field(min_length=1)
    message: str = Field(min_length=1)

    model_config = ConfigDict(extra="forbid")


class RenderError(BaseModel):
    code: str = Field(min_length=1)
    message: str = Field(min_length=1)

    model_config = ConfigDict(extra="forbid")


class LatexCompileResult(BaseModel):
    success: bool
    compiler: str | None = None
    tex_path: str | None = None
    pdf_path: str | None = None
    log_path: str | None = None
    stdout: str = ""
    stderr: str = ""
    errors: list[RenderError] = Field(default_factory=list)
    warnings: list[RenderWarning] = Field(default_factory=list)
    duration_ms: int = 0

    model_config = ConfigDict(extra="forbid")


class RenderedArtifact(BaseModel):
    artifact_id: str
    artifact_type: str = Field(pattern="^(resume|cover_letter)$")
    chat_id: str | None = None
    tex_path: str
    pdf_path: str | None = None
    log_path: str | None = None
    page_count: int | None = None
    compile_success: bool
    validation_status: str = Field(pattern="^(valid|invalid|warning)$")
    warnings: list[RenderWarning] = Field(default_factory=list)
    errors: list[RenderError] = Field(default_factory=list)
    created_at: datetime | None = None

    model_config = ConfigDict(extra="forbid")


class RenderResult(BaseModel):
    artifact: RenderedArtifact
    compile_result: LatexCompileResult

    model_config = ConfigDict(extra="forbid")


class ApplicationRenderResult(BaseModel):
    resume: RenderResult
    cover_letter: RenderResult

    model_config = ConfigDict(extra="forbid")
