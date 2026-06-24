from app.db.base import Base
from app.db.models import (  # noqa: F401
    Application,
    AppSetting,
    Chat,
    Contact,
    CoverLetterContentRecord,
    Document,
    FitReport,
    GeneratedArtifact,
    Memory,
    Message,
    Note,
    Reference,
    ResumeContentRecord,
    SelectedProject,
    StructuredExtraction,
    ValidationResult,
)
from app.db.session import get_engine


def init_db() -> None:
    Base.metadata.create_all(bind=get_engine())
