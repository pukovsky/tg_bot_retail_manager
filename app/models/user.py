from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    BigInteger,
    Boolean,
    DateTime,
    ForeignKey,
    String,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from app.models.client import Client, Order


class User(Base):
    __tablename__ = "users"
    __table_args__ = {"comment": "Users white list and their activity status"}

    id: Mapped[int] = mapped_column(primary_key=True)
    tg_user_id: Mapped[int] = mapped_column(
        BigInteger,
        unique=True,
        nullable=False,
        index=True,
        comment="Telegram ID",
    )
    tg_username: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
        comment="Username in Telegram",
    )
    full_name: Mapped[str | None] = mapped_column(
        String(200),
        nullable=True,
        comment="user name",
    )
    role: Mapped[str] = mapped_column(
        String(32),
        default="client",
        nullable=False,
        comment="role: admin, manager, client",
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
        comment="is user active",
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    client_id: Mapped[int | None] = mapped_column(
        ForeignKey("clients.id"),
        nullable=True,
        index=True,
        comment="Organization this user belongs to",
    )

    client: Mapped["Client | None"] = relationship(
        back_populates="users",
    )

    created_orders: Mapped[list["Order"]] = relationship(
        back_populates="created_by",
    )
