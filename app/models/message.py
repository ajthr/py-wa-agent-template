"""SQLAlchemy models for conversation storage."""

from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import DeclarativeBase, relationship


class Base(DeclarativeBase):
    """Base class for all models."""


class Contact(Base):
    """A WhatsApp user, identified by persistent wa_id."""

    __tablename__ = "contacts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    wa_id = Column(String, unique=True, nullable=False, index=True)
    phone_number = Column(String, nullable=False, index=True)
    wa_name = Column(String, nullable=True)
    created_at = Column(
        DateTime, default=lambda: datetime.now(timezone.utc), nullable=False
    )

    messages = relationship("Message", back_populates="contact")



class Message(Base):
    """A single inbound WhatsApp message (text or image)."""

    __tablename__ = "messages"
    __table_args__ = (UniqueConstraint("wa_message_id", name="uq_wa_message_id"),)

    id = Column(Integer, primary_key=True, autoincrement=True)
    contact_id = Column(Integer, ForeignKey("contacts.id"), nullable=False, index=True)
    wa_message_id = Column(String, unique=True, nullable=False, index=True)
    role = Column(String, nullable=False, default="user")  # "user" or "bot"
    message_type = Column(String, nullable=False)  # "text", "image", etc.
    text_content = Column(Text, nullable=True)
    media_path = Column(String, nullable=True)
    mime_type = Column(String, nullable=True)
    caption = Column(Text, nullable=True)
    timestamp = Column(DateTime, nullable=False)
    created_at = Column(
        DateTime, default=lambda: datetime.now(timezone.utc), nullable=False
    )

    contact = relationship("Contact", back_populates="messages")
