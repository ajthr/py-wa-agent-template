"""Webhook endpoints for the Meta WhatsApp Cloud API."""

import logging

from fastapi import APIRouter, Query, Request, Response

from app.core.config import settings
from app.services.whatsapp import send_message

logger = logging.getLogger(__name__)
router = APIRouter()


# ── Webhook Verification ─────────────────────────────────────────────
@router.get("/webhook")
async def verify_webhook(
    response: Response,
    hub_mode: str | None = Query(None, alias="hub.mode"),
    hub_verify_token: str | None = Query(None, alias="hub.verify_token"),
    hub_challenge: str | None = Query(None, alias="hub.challenge"),
):
    """Respond to Meta's webhook verification challenge.

    Meta sends a GET with hub.mode, hub.verify_token, and
    hub.challenge.  We must return the challenge value as plain
    text if the verify token matches.
    """
    if hub_mode == "subscribe" and hub_verify_token == settings.webhook_verify_token:
        logger.info("Webhook verified successfully.")
        response.headers["Content-Type"] = "text/plain"
        return Response(content=hub_challenge, media_type="text/plain")

    logger.warning("Webhook verification failed — token mismatch.")
    return Response(content="Forbidden", status_code=403)


# ── Incoming Messages ─────────────────────────────────────────────────
@router.post("/webhook")
async def handle_webhook(request: Request):
    """Process incoming WhatsApp messages and send a reply.

    Meta expects a 200 response quickly; any non-2xx triggers
    retries with exponential back-off.
    """
    body = await request.json()
    logger.debug("Webhook payload: %s", body)

    try:
        for entry in body.get("entry", []):
            for change in entry.get("changes", []):
                value = change.get("value", {})
                messages = value.get("messages", [])

                for message in messages:
                    if message.get("type") == "text":
                        sender = message["from"]
                        text = message["text"]["body"]

                        logger.info(
                            "Received message from %s: %s", sender, text
                        )

                        # Echo the message back (replace with custom logic)
                        reply = f"You said: {text}"
                        await send_message(to=sender, body=reply)
    except Exception:
        logger.exception("Error processing webhook payload")

    # Always return 200 to prevent Meta retries
    return {"status": "ok"}
