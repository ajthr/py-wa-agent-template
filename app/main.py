"""FastAPI application entry point."""

import logging
from contextlib import asynccontextmanager
from pathlib import Path

import uvicorn
from fastapi import FastAPI

from app.api.webhook import router as webhook_router
from app.core.config import APP_METADATA, settings
from app.core.database import init_db

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s — %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup / shutdown hooks."""
    # Local filesystem dirs (needed for SQLite or local storage)
    if "sqlite" in settings.database_url:
        Path(settings.database_url.split("///")[-1]).parent.mkdir(
            parents=True, exist_ok=True
        )
    if settings.storage_backend == "local":
        Path(settings.media_dir).mkdir(parents=True, exist_ok=True)

    await init_db()
    logger.info(
        "%s initialised — env=%s version=%s",
        APP_METADATA.get("name", "AMD WhatsApp Bot"),
        settings.app_env,
        APP_METADATA.get("version", "0.1.0"),
    )

    yield


app = FastAPI(
    title=APP_METADATA.get("name", "AMD WhatsApp Bot"),
    description=APP_METADATA.get("description", ""),
    version=APP_METADATA.get("version", "0.1.0"),
    lifespan=lifespan,
)

app.include_router(webhook_router)


@app.get("/health")
async def health_check():
    """Simple liveness probe."""
    return {"status": "ok"}


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=settings.app_host,
        port=settings.app_port,
        reload=True,
    )
