"""FastAPI application entry point."""

import uvicorn
from fastapi import FastAPI

app = FastAPI(
    title="AMD WhatsApp Bot",
    description="A FastAPI server.",
    version="0.0.1",
)

@app.get("/health")
async def health_check():
    """Simple liveness probe."""
    return {"status": "ok"}

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        reload=True,
    )
