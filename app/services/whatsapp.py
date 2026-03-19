"""WhatsApp Cloud API service — send outbound messages."""

import logging

import httpx

from app.core.config import settings

logger = logging.getLogger(__name__)

MESSAGES_URL = (
    f"https://graph.facebook.com/{settings.meta_api_version}"
    f"/{settings.whatsapp_phone_number_id}/messages"
)


async def send_message(to: str, body: str) -> dict:
    """Send a text message to a WhatsApp number.

    Args:
        to:   Recipient phone number in international format (e.g. "919876543210").
        body: The text content of the message.

    Returns:
        The JSON response from the Meta Graph API.
    """
    headers = {
        "Authorization": f"Bearer {settings.whatsapp_api_token}",
        "Content-Type": "application/json",
    }
    payload = {
        "messaging_product": "whatsapp",
        "recipient_type": "individual",
        "to": to,
        "type": "text",
        "text": {"preview_url": False, "body": body},
    }

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(
            MESSAGES_URL, headers=headers, json=payload
        )

    data = response.json()

    if response.is_success:
        logger.info("Message sent to %s — id: %s", to, data)
    else:
        logger.error(
            "Failed to send message to %s — %s %s",
            to,
            response.status_code,
            data,
        )

    return data


async def mark_message_read(message_id: str) -> dict:
    """Send a read receipt for an incoming message.
    
    Args:
        message_id: The `wa_message_id` of the incoming message.
    """
    headers = {
        "Authorization": f"Bearer {settings.whatsapp_api_token}",
        "Content-Type": "application/json",
    }
    payload = {
        "messaging_product": "whatsapp",
        "status": "read",
        "message_id": message_id,
    }

    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.post(
            MESSAGES_URL, headers=headers, json=payload
        )

    if response.is_success:
        logger.debug("Marked message %s as read.", message_id)
    else:
        logger.warning(
            "Failed to mark message %s as read — %s",
            message_id,
            response.text,
        )

    return response.json()

