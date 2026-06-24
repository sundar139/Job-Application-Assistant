from app.db.base import Base
from app.db.models import (  # noqa: F401
    Application,
    AppSetting,
    Chat,
    Contact,
    ContactEvent,
    CoverLetterContentRecord,
    Document,
    FitReport,
    GeneratedArtifact,
    GeneratedEmailRecord,
    Memory,
    Message,
    NetworkingPlanRecord,
    Note,
    Reference,
    ResumeContentRecord,
    SelectedProject,
    StrategyPackageRecord,
    StructuredExtraction,
    ValidationResult,
)
from app.db.session import get_engine


def init_db() -> None:
    Base.metadata.create_all(bind=get_engine())
