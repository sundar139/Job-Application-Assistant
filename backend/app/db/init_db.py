from pathlib import Path

from sqlalchemy.engine import make_url

from app.core.config import get_settings
from app.db.base import Base
from app.db.models import (  # noqa: F401
    Application,
    AppSetting,
    Chat,
    ClaimRiskRecord,
    Contact,
    ContactEvent,
    CoverLetterContentRecord,
    DashboardSnapshotRecord,
    Document,
    EvaluationMetricRecord,
    EvidenceTraceRecord,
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


def _ensure_runtime_directories() -> None:
    """Create the local-first data directories before opening the database.

    SQLite will not create a missing parent directory, so a fresh checkout that
    runs ``uvicorn app.main:app`` (with the default ``sqlite:///./data/app.db``)
    would crash on startup. Creating the directories here keeps startup working
    without requiring the user to pre-create ``data/``.
    """
    settings = get_settings()
    url = make_url(settings.database_url)
    if url.drivername.startswith("sqlite") and url.database and url.database != ":memory:":
        Path(url.database).parent.mkdir(parents=True, exist_ok=True)
    Path(settings.storage_dir).mkdir(parents=True, exist_ok=True)


def init_db() -> None:
    _ensure_runtime_directories()
    Base.metadata.create_all(bind=get_engine())
