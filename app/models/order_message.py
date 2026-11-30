from datetime import datetime

from sqlalchemy import (
    BigInteger,
    DateTime,
    ForeignKey,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class OrderMessage(Base):
    __tablename__ = "order_messages"
    __table_args__ = {
        "comment": "Customers messages, saved during order creation"
    }

    id: Mapped[int] = mapped_column(primary_key=True)
    order_id: Mapped[int] = mapped_column(
        ForeignKey("orders.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="Order draft which is connected to a message",
    )
    telegram_user_id: Mapped[int] = mapped_column(
        BigInteger,
        nullable=False,
        index=True,
        comment="Telegram ID of the message author",
    )
    message_type: Mapped[str] = mapped_column(
        String(20),
        default="text",
        nullable=False,
        comment="Message type: text, voice, image, document",
    )
    tg_message_id: Mapped[int | None] = mapped_column(
        BigInteger,
        nullable=True,
        comment="ID of message in Telegram",
    )
    text: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        comment="Message text ",
    )
    file_id: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
        comment="file_id of attachment if the message isn't in a text form",
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
        comment="The time when message was reveived in UTC",
    )

    order: Mapped["Order"] = relationship(back_populates="messages")