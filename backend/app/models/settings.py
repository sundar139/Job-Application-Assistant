from pydantic import BaseModel, ConfigDict, Field

from app.core.config import get_settings


class SavedMemories(BaseModel):
    preferred_resume_style: str = ""
    target_roles: list[str] = Field(default_factory=list)
    location_preferences: list[str] = Field(default_factory=list)
    work_authorization_wording: str = ""
    preferred_project_ordering: str = ""
    tone_preferences: str = ""
    default_output_mode: str = "pdf"


class ModelSettings(BaseModel):
    jd_parser_model: str
    fit_scorer_model: str
    resume_generator_model: str
    cover_letter_generator_model: str
    embedding_model: str


class PdfSettings(BaseModel):
    resume_template: str = "default"
    cover_letter_template: str = "default"
    enforce_one_page: bool = True
    compile_engine: str = "tectonic"
    font_size_mode: str = "standard"
    margin_mode: str = "standard"


class AppSettings(BaseModel):
    saved_memories: SavedMemories = Field(default_factory=SavedMemories)
    model: ModelSettings
    pdf: PdfSettings = Field(default_factory=PdfSettings)

    model_config = ConfigDict(protected_namespaces=())


def default_model_settings() -> ModelSettings:
    settings = get_settings()
    return ModelSettings(
        jd_parser_model=settings.ollama_jd_model,
        fit_scorer_model=settings.ollama_fit_model,
        resume_generator_model=settings.ollama_resume_model,
        cover_letter_generator_model=settings.ollama_cover_letter_model,
        embedding_model=settings.ollama_embedding_model,
    )


def default_app_settings() -> AppSettings:
    return AppSettings(
        saved_memories=SavedMemories(),
        model=default_model_settings(),
        pdf=PdfSettings(),
    )


class MemoryCreate(BaseModel):
    key: str = Field(min_length=1)
    value: str


class MemoryRead(BaseModel):
    id: str
    key: str
    value: str

    model_config = ConfigDict(from_attributes=True)


class NoteCreate(BaseModel):
    content: str = Field(min_length=1)


class NoteRead(BaseModel):
    id: str
    content: str

    model_config = ConfigDict(from_attributes=True)


class ReferenceCreate(BaseModel):
    source_type: str = Field(min_length=1)
    source_value: str = Field(min_length=1)


class ReferenceRead(BaseModel):
    id: str
    source_type: str
    source_value: str

    model_config = ConfigDict(from_attributes=True)
