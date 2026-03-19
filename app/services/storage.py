"""Persist incoming messages and media to the database."""

import logging
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.core.database import get_session
from app.models.message import Contact, Message
from app.services.media import download_media

logger = logging.getLogger(__name__)


async def _get_or_create_contact(
    wa_id: str, phone_number: str, wa_name: str | None = None
) -> int:
    """Return the contact ID for a wa_id, creating if needed.

    Updates phone_number and wa_name if they have changed.
    """
    session = await get_session()
    async with session.begin():
        result = await session.execute(select(Contact).where(Contact.wa_id == wa_id))
        contact = result.scalar_one_or_none()

        if contact:
            # Update name or phone if changed
            changed = False
            if wa_name and contact.wa_name != wa_name:
                contact.wa_name = wa_name
                changed = True
            if contact.phone_number != phone_number:
                contact.phone_number = phone_number
                changed = True

            if changed:
                session.add(contact)
            return contact.id

        contact = Contact(wa_id=wa_id, phone_number=phone_number, wa_name=wa_name)
        session.add(contact)
        await session.flush()
        return contact.id


async def store_text_message(
    wa_message_id: str,
    wa_id: str,
    phone_number: str,
    text: str,
    timestamp: float,
    wa_name: str | None = None,
) -> bool:
    """Store a text message. Returns False if duplicate."""
    contact_id = await _get_or_create_contact(wa_id, phone_number, wa_name)
    msg_time = datetime.fromtimestamp(int(timestamp), tz=timezone.utc)

    session = await get_session()
    try:
        async with session.begin():
            message = Message(
                contact_id=contact_id,
                wa_message_id=wa_message_id,
                message_type="text",
                text_content=text,
                timestamp=msg_time,
            )
            session.add(message)
        logger.info("Stored text message %s from %s", wa_message_id, wa_id)
        return True
    except IntegrityError:
        logger.debug("Duplicate message %s — skipped", wa_message_id)
        return False


async def store_media_message(
    wa_message_id: str,
    wa_id: str,
    phone_number: str,
    media_id: str,
    message_type: str,
    timestamp: float,
    caption: str | None = None,
    wa_name: str | None = None,
) -> bool:
    """Download and store a media message (image, audio, document, video). Returns False if duplicate."""
    contact_id = await _get_or_create_contact(wa_id, phone_number, wa_name)
    msg_time = datetime.fromtimestamp(int(timestamp), tz=timezone.utc)

    # Download the image using wa_id for folder naming
    file_path, mime_type = await download_media(media_id, wa_id)

    session = await get_session()
    try:
        async with session.begin():
            message = Message(
                contact_id=contact_id,
                wa_message_id=wa_message_id,
                message_type=message_type,
                media_path=str(file_path),
                mime_type=mime_type,
                caption=caption,
                timestamp=msg_time,
            )
            session.add(message)
        logger.info("Stored %s message %s from %s", message_type, wa_message_id, wa_id)
        return True
    except IntegrityError:
        logger.debug("Duplicate message %s — skipped", wa_message_id)
        return False


async def store_bot_message(
    wa_message_id: str,
    wa_id: str,
    text: str,
) -> bool:
    """Store an outbound text message sent by the bot."""
    # We pass wa_id twice since we might not know the exact phone_number right here,
    # but the wa_id lookup is robust.
    contact_id = await _get_or_create_contact(wa_id, wa_id)
    msg_time = datetime.now(timezone.utc)

    session = await get_session()
    try:
        async with session.begin():
            message = Message(
                contact_id=contact_id,
                wa_message_id=wa_message_id,
                role="bot",
                message_type="text",
                text_content=text,
                timestamp=msg_time,
            )
            session.add(message)
        logger.info("Stored bot reply %s to %s", wa_message_id, wa_id)
        return True
    except IntegrityError:
        return False


async def get_conversation_history(wa_id: str, limit: int = 10) -> list[dict[str, str]]:
    """Retrieve the recent conversation history formatted for LLMs.
    
    Returns chronological order:
    [{"role": "user", "content": "hello"}, {"role": "model", "content": "hi"}]
    """
    session = await get_session()
    async with session.begin():
        result = await session.execute(select(Contact).where(Contact.wa_id == wa_id))
        contact = result.scalar_one_or_none()
        if not contact:
            return []

        stmt = (
            select(Message)
            .where(Message.contact_id == contact.id)
            .order_by(Message.timestamp.desc())
            .limit(limit)
        )
        msg_result = await session.execute(stmt)
        # Reverse to get chronological order (oldest first for prompt context)
        messages = list(msg_result.scalars())[::-1]

        history = []
        for msg in messages:
            content = msg.text_content if msg.message_type == "text" else f"*[Image received: {msg.caption or 'No caption'}]*"
            
            # Map DB roles to typical LLM roles (user / model)
            role = "model" if msg.role == "bot" else "user"
            history.append({"role": role, "content": str(content)})
            
        return history

