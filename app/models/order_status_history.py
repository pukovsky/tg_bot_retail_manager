from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class OrderStatusHistory(Base):
    """Stores the history of order status changes."""

    __tablename__ = "order_status_history"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        comment="Unique identifier of the status history record.",
    )

    order_id: Mapped[int] = mapped_column(
        ForeignKey("orders.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="ID of the order whose status was changed.",
    )

    old_status: Mapped[str | None] = mapped_column(
        String(40),
        nullable=True,
        comment="Previous order status. NULL for the initial status assignment.",
    )

    new_status: Mapped[str] = mapped_column(
        String(40),
        nullable=False,
        comment="New order status after the change.",
    )

    changed_by_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        comment="Type of actor who initiated the change: client, manager, or system.",
    )

    changed_by_user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id"),
        nullable=True,
        comment="ID of the user who initiated the change. NULL for automated system actions.",
    )

    comment: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        comment="Optional explanation of the status change, such as a cancellation reason.",
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
        comment="Timestamp when the status change was recorded.",
    )

    order: Mapped["Order"] = relationship(
        back_populates="status_history",
    )
