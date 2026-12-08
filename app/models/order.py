from datetime import date, datetime, time
from typing import TYPE_CHECKING

from sqlalchemy import (
    Date,
    DateTime,
    ForeignKey,
    Index,
    String,
    Text,
    Time,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from app.models.client import Client
    from app.models.user import User
    from app.models.order_recognition_result import OrderRecognitionResult


class Order(Base):
    __tablename__ = "orders"
    __table_args__ = (
        Index(
            "uq_orders_one_draft_per_user",
            "created_by_user_id",
            unique=True,
            postgresql_where=text("status = 'draft'"),
        ),
        {"comment": "Customer orders received via the Telegram bot"},
    )

    id: Mapped[int] = mapped_column(
        primary_key=True,
        comment="Unique order identifier",
    )

    source_file_id: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
        comment="Telegram file_id of the original attachment",
    )
    raw_text: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        comment="Original message text or attachment caption",
    )
    parsed_text: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        comment="Recognized text after transcription or OCR",
    )
    delivery_date: Mapped[date | None] = mapped_column(
        Date,
        nullable=True,
        comment="Requested delivery date in Samara time",
    )
    delivery_time: Mapped[time | None] = mapped_column(
        Time,
        nullable=True,
        comment="Requested delivery time in Samara time",
    )
    delivery_note: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
        comment="Original delivery time description, e.g., tomorrow morning",
    )
    status: Mapped[str] = mapped_column(
        String(40),
        nullable=False,
        default="draft",
        index=True,
        comment="Current order processing status",
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
        comment="Order creation timestamp in UTC",
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
        comment="Last order update timestamp in UTC",
    )

    items: Mapped[list["OrderItem"]] = relationship(
        back_populates="order",
        cascade="all, delete-orphan",
    )

    messages: Mapped[list["OrderMessage"]] = relationship(
        back_populates="order",
        cascade="all, delete-orphan",
        order_by="OrderMessage.id",
    )

    client_id: Mapped[int] = mapped_column(
        ForeignKey("clients.id"),
        nullable=False,
        index=True,
    )

    created_by_user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False,
        index=True,
    )

    client: Mapped["Client | None"] = relationship(
        back_populates="orders",
    )

    created_by: Mapped["User | None"] = relationship(
        back_populates="created_orders",
    )

    status_history: Mapped[list["OrderStatusHistory"]] = relationship(
        back_populates="order",
        cascade="all, delete-orphan",
        order_by="OrderStatusHistory.created_at",
    )

    recognition_results: Mapped[list["OrderRecognitionResult"]] = relationship(
        back_populates="order",
        cascade="all, delete-orphan",
        order_by="OrderRecognitionResult.created_at",
    )
