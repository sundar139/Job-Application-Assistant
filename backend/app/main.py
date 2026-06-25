import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes.chats import router as chats_router
from app.api.routes.cover_letter import router as cover_letter_router
from app.api.routes.dashboard import router as dashboard_router
from app.api.routes.desktop import router as desktop_router
from app.api.routes.documents import router as documents_router
from app.api.routes.extraction import router as extraction_router
from app.api.routes.fit import router as fit_router
from app.api.routes.health import router as health_router
from app.api.routes.metrics import router as metrics_router
from app.api.routes.networking import router as networking_router
from app.api.routes.rendering import router as rendering_router
from app.api.routes.resume import router as resume_router
from app.api.routes.settings import router as settings_router
from app.api.routes.strategy import router as strategy_router
from app.core.config import get_settings
from app.core.logging import configure_logging
from app.db.init_db import init_db


@asynccontextmanager
async def lifespan(_: FastAPI):
    configure_logging()
    if os.getenv("SKIP_STARTUP_DB_INIT", "0") != "1":
        init_db()
    yield


app = FastAPI(title="Job Application Assistant Backend", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=get_settings().cors_allow_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router)
app.include_router(chats_router)
app.include_router(documents_router)
app.include_router(extraction_router)
app.include_router(fit_router)
app.include_router(resume_router)
app.include_router(cover_letter_router)
app.include_router(rendering_router)
app.include_router(settings_router)
app.include_router(desktop_router)
app.include_router(strategy_router)
app.include_router(networking_router)
app.include_router(metrics_router)
app.include_router(dashboard_router)
