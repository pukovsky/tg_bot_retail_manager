from decimal import Decimal

from sqlalchemy import (
    ForeignKey,
    Numeric,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

class OrderItem(Base):
    __tablename__ = "order_items"
    __table_args__ = {
        "comment": "Products positions inside an order"
    }

    id: Mapped[int] = mapped_column(
        primary_key=True,
        comment="Unique ID of a position inside an order",
    )
    order_id: Mapped[int] = mapped_column(
        ForeignKey("orders.id"),
        nullable=False,
        index=True,
        comment="ID of a parent order",
    )
    product_name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        comment="Product name, delivered from a clients message",
    )
    quantity: Mapped[Decimal] = mapped_column(
        Numeric(12, 3),
        nullable=False,
        comment="requested quantity",
    )
    unit: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        comment="Unit: kg, l, num etc.",
    )
    confidence: Mapped[Decimal | None] = mapped_column(
        Numeric(4, 3),
        nullable=True,
        comment="AI confidence score in item recognition accuracy",
    )

    order: Mapped["Order"] = relationship(
        back_populates="items",
    )

