from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from app.models import Order, User


class Client(Base):
    __tablename__ = "clients"
    __table_args__ = {"comment": "Organizations registered in the system"}

    id: Mapped[int] = mapped_column(primary_key=True)

    name: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
        comment="Organization name",
    )

    address: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        comment="Organization delivery address",
    )

    contact_info: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        comment="Organization contact information",
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    users: Mapped[list["User"]] = relationship(
        back_populates="client",
    )

    orders: Mapped[list["Order"]] = relationship(
        back_populates="client",
    )
