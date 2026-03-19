"""FastAPI application entry point."""

import logging

import uvicorn
from fastapi import FastAPI

from app.api.webhook import router as webhook_router
from app.core.config import settings

# ── Logging ───────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s — %(message)s",
)
logger = logging.getLogger(__name__)

# ── App ───────────────────────────────────────────────────────────────
app = FastAPI(
    title="AMD WhatsApp Bot",
    description="A FastAPI server that responds to WhatsApp messages via the Meta Cloud API.",
    version="0.1.0",
)

app.include_router(webhook_router)


@app.get("/health")
async def health_check():
    """Simple liveness probe."""
    return {"status": "ok"}


# ── Run (development) ────────────────────────────────────────────────
if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=settings.app_host,
        port=settings.app_port,
        reload=True,
    )
