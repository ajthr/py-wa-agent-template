"""Webhook endpoints for the Meta WhatsApp Cloud API."""

import logging

from fastapi import APIRouter, BackgroundTasks, Query, Request, Response

from app.core.config import settings
from app.services.storage import store_media_message, store_text_message, store_bot_message
from app.services.whatsapp import send_message, mark_message_read

logger = logging.getLogger(__name__)
router = APIRouter()


# ### Webhook Verification ###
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


# ### Incoming Messages ###
async def process_message_task(
    msg_type: str,
    msg_id: str,
    sender: str,
    wa_id: str,
    text: str | None,
    media_id: str | None,
    caption: str | None,
    ts: str,
    wa_name: str | None,
):
    """Background task to store data, call LLM, and send reply without blocking the webhook."""
    
    # 1. Mark incoming message as read
    await mark_message_read(msg_id)

    # 2. Store incoming message
    if msg_type == "text":
        logger.info("Processing text from %s (wa_id=%s): %s", sender, wa_id, text)
        await store_text_message(
            wa_message_id=msg_id,
            wa_id=wa_id,
            phone_number=sender,
            text=text,  # type: ignore
            timestamp=ts,
            wa_name=wa_name,
        )
    elif msg_type in ("image", "audio", "video", "document", "sticker", "voice"):
        logger.info("Processing %s from %s (wa_id=%s, media_id=%s)", msg_type, sender, wa_id, media_id)
        await store_media_message(
            wa_message_id=msg_id,
            wa_id=wa_id,
            phone_number=sender,
            media_id=media_id,  # type: ignore
            message_type=msg_type,
            timestamp=ts,
            caption=caption,
            wa_name=wa_name,
        )

    # 3. TODO: LLM Generation (History retrieval + RAG search + Gemini prompt)
    reply_text = f"Draft LLM Reply for: {text or caption or f'a {msg_type} message'}"

    # 4. Send reply via Meta API
    response_data = await send_message(to=sender, body=reply_text)

    # 5. Store bot reply in DB for context history
    bot_msg_id = response_data.get("messages", [{}])[0].get("id")
    if bot_msg_id:
        await store_bot_message(bot_msg_id, wa_id, reply_text)


@router.post("/webhook")
async def handle_webhook(request: Request, background_tasks: BackgroundTasks):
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
                    sender = message["from"]  # Current phone number

                    wa_id = sender  # Fallback to sender if wa_id not found in contacts
                    wa_name = None

                    # Try to find wa_id and name in the contacts metadata
                    for contact in value.get("contacts", []):
                        if contact.get("wa_id") == sender or contact.get("wa_id") in sender:
                            wa_id = contact.get("wa_id", sender)
                            wa_name = contact.get("profile", {}).get("name")
                            break

                    msg_id = message["id"]
                    ts = message.get("timestamp", "0")
                    msg_type = message.get("type")

                    if msg_type == "text":
                        text = message["text"]["body"]
                        background_tasks.add_task(
                            process_message_task,
                            msg_type, msg_id, sender, wa_id, text, None, None, ts, wa_name
                        )

                    elif msg_type in ("image", "audio", "video", "document", "sticker", "voice"):
                        # WhatsApp payload structure places media_id inside a key matching the type
                        # e.g., {"type": "audio", "audio": {"id": "..."}}
                        media_obj = message.get(msg_type, {})
                        media_id = media_obj.get("id")
                        caption = media_obj.get("caption")
                        background_tasks.add_task(
                            process_message_task,
                            msg_type, msg_id, sender, wa_id, None, media_id, caption, ts, wa_name
                        )


    except Exception:
        logger.exception("Error scheduling webhook message processing")

    # Always return 200 to prevent Meta retries
    return Response(content="OK", status_code=200)
