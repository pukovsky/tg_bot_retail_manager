from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload, sessionmaker

from app.models import Order, OrderMessage, User


def get_active_client_user(
    session: Session,
    telegram_user_id: int,
) -> User | None:
    """Find an active client user who is assigned to an organization."""
    return session.scalar(
        select(User).where(
            User.tg_user_id == telegram_user_id,
            User.is_active.is_(True),
            User.role == "client",
            User.client_id.is_not(None),
        )
    )


def create_draft_order(
    session_factory: sessionmaker,
    telegram_user_id: int,
) -> tuple[int | None, bool, str]:
    with session_factory() as session:
        user = get_active_client_user(session, telegram_user_id)

        if user is None:
            return None, False, "no_access"

        existing_order_id = session.scalar(
            select(Order.id).where(
                Order.created_by_user_id == user.id,
                Order.status == "draft",
            )
        )

        if existing_order_id is not None:
            return existing_order_id, False, "exists"

        order = Order(
            client_id=user.client_id,
            created_by_user_id=user.id,
            status="draft",
        )

        session.add(order)
        session.commit()
        session.refresh(order)

        return order.id, True, "created"


def save_order_message(
    session_factory: sessionmaker,
    telegram_user_id: int,
    text: str,
    tg_message_id: int,
) -> int | None:
    with session_factory() as session:
        user = get_active_client_user(session, telegram_user_id)

        if user is None:
            return None

        order = session.scalar(
            select(Order).where(
                Order.created_by_user_id == user.id,
                Order.client_id == user.client_id,
                Order.status == "draft",
            )
        )

        if order is None:
            return None

        order_message = OrderMessage(
            order_id=order.id,
            telegram_user_id=telegram_user_id,
            message_type="text",
            tg_message_id=tg_message_id,
            text=text,
        )

        session.add(order_message)
        session.commit()

        return order.id


def submit_order(
    session_factory: sessionmaker,
    telegram_user_id: int,
) -> str:
    with session_factory() as session:
        user = get_active_client_user(session, telegram_user_id)

        if user is None:
            return "no_access"

        order = session.scalar(
            select(Order)
            .where(
                Order.created_by_user_id == user.id,
                Order.client_id == user.client_id,
                Order.status == "draft",
            )
            .options(selectinload(Order.messages))
        )

        if order is None:
            return "not_found"

        if not order.messages:
            return "empty"

        order.status = "pending_processing"
        session.commit()

        return "submitted"


def cancel_order(
    session_factory: sessionmaker,
    telegram_user_id: int,
) -> bool:
    """Cancel the current user's own draft."""
    with session_factory() as session:
        user = get_active_client_user(session, telegram_user_id)

        if user is None:
            return False

        order = session.scalar(
            select(Order).where(
                Order.created_by_user_id == user.id,
                Order.client_id == user.client_id,
                Order.status == "draft",
            )
        )

        if order is None:
            return False

        order.status = "cancelled"
        session.commit()

        return True


def get_client_orders(
    session_factory: sessionmaker,
    telegram_user_id: int,
    limit: int = 20,
) -> list[dict] | None:
    """Get recent orders belonging to the user's organization."""
    with session_factory() as session:
        user = get_active_client_user(session, telegram_user_id)

        if user is None:
            return None

        orders = session.scalars(
            select(Order)
            .where(Order.client_id == user.client_id)
            .options(selectinload(Order.created_by))
            .order_by(Order.created_at.desc())
            .limit(limit)
        ).all()

        return [
            {
                "id": order.id,
                "status": order.status,
                "created_at": order.created_at,
                "created_by": (
                    order.created_by.full_name
                    or order.created_by.tg_username
                    or str(order.created_by.tg_user_id)
                ),
            }
            for order in orders
        ]


def get_order_details(
    session_factory: sessionmaker,
    telegram_user_id: int,
    order_id: int,
) -> dict | None:
    """Get one order with its messages, if it belongs to the user's organization."""
    with session_factory() as session:
        user = get_active_client_user(session, telegram_user_id)

        if user is None:
            return None

        order = session.scalar(
            select(Order)
            .where(
                Order.id == order_id,
                Order.client_id == user.client_id,
            )
            .options(
                selectinload(Order.messages),
                selectinload(Order.created_by),
            )
        )

        if order is None:
            return None

        creator = order.created_by

        return {
            "id": order.id,
            "status": order.status,
            "created_at": order.created_at,
            "created_by": (
                creator.full_name or creator.tg_username or str(creator.tg_user_id)
            ),
            "messages": [
                {
                    "text": message.text,
                    "created_at": message.created_at,
                    "telegram_user_id": message.telegram_user_id,
                }
                for message in order.messages
            ],
        }


def cancel_client_order(
    session_factory: sessionmaker,
    telegram_user_id: int,
    order_id: int,
) -> str:
    """Cancel an active order belonging to the user's organization."""
    with session_factory() as session:
        user = get_active_client_user(session, telegram_user_id)

        if user is None:
            return "no_access"

        order = session.scalar(
            select(Order).where(
                Order.id == order_id,
                Order.client_id == user.client_id,
            )
        )

        if order is None:
            return "not_found"

        if order.status in {"cancelled", "confirmed"}:
            return "already_finished"

        order.status = "cancelled"
        session.commit()

        return "cancelled"
