from datetime import date, datetime, time

from sqlalchemy import (
    BigInteger,
    Date,
    DateTime,
    Index,
    String,
    Text,
    text,
    Time,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Order(Base):
    __tablename__ = "orders"
    __table_args__ = (
        Index(
            "uq_orders_one_draft_per_user",
            "telegram_user_id",
            unique=True,
            postgresql_where=text("status = 'draft'"),
        ),
        {"comment": "Customer orders received via the Telegram bot"},
    )

    id: Mapped[int] = mapped_column(
        primary_key=True,
        comment="Unique order identifier",
    )
    telegram_user_id: Mapped[int] = mapped_column(
        BigInteger,
        nullable=False,
        index=True,
        comment="Telegram ID of the user who submitted the order",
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