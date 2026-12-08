from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from app.models.order import Order


class OrderRecognitionResult(Base):
    __tablename__ = "order_recognition_results"
    __table_args__ = {"comment": "AI recognition results for customer orders"}

    id: Mapped[int] = mapped_column(
        primary_key=True,
        comment="Unique recognition result ID",
    )

    order_id: Mapped[int] = mapped_column(
        ForeignKey("orders.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="ID of the recognized order",
    )

    recognized_items: Mapped[list[dict]] = mapped_column(
        JSONB,
        nullable=False,
        default=list,
        comment="Successfully recognized products",
    )

    unrecognized_items: Mapped[list[dict]] = mapped_column(
        JSONB,
        nullable=False,
        default=list,
        comment="Products that could not be recognized",
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
        comment="Recognition timestamp in UTC",
    )

    order: Mapped["Order"] = relationship(
        back_populates="recognition_results",
    )
