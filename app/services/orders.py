from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload, sessionmaker

from app.models import Order, OrderMessage, User, OrderStatusHistory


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
        session.flush()

        session.add(
            OrderStatusHistory(
                order_id=order.id,
                old_status=None,
                new_status="draft",
                changed_by_type="client",
                changed_by_user_id=user.id,
            )
        )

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

        _change_order_status(
            session=session,
            order=order,
            new_status="pending_processing",
            changed_by_type="client",
            changed_by_user_id=user.id,
        )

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

        _change_order_status(
            session=session,
            order=order,
            new_status="cancelled",
            changed_by_type="client",
            changed_by_user_id=user.id,
        )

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


def get_manager_orders(
    db: Session,
    limit: int = 100,
) -> list[dict]:
    """Get recent orders from all clients for the manager interface."""

    orders = db.scalars(
        select(Order)
        .options(
            selectinload(Order.client),
            selectinload(Order.created_by),
        )
        .order_by(Order.created_at.desc(), Order.id.desc())
        .limit(limit)
    ).all()

    return [
        {
            "id": order.id,
            "status": order.status,
            "created_at": order.created_at,
            "client_name": order.client.name,
            "created_by": (
                order.created_by.full_name
                or order.created_by.tg_username
                or str(order.created_by.tg_user_id)
            ),
        }
        for order in orders
    ]


def get_manager_order_details(
    db: Session,
    order_id: int,
) -> dict | None:
    """Get one order with its related data for the manager interface."""

    order = db.scalar(
        select(Order)
        .where(Order.id == order_id)
        .options(
            selectinload(Order.client),
            selectinload(Order.created_by),
            selectinload(Order.items),
            selectinload(Order.messages),
            selectinload(Order.status_history),
        )
    )

    if order is None:
        return None

    creator = order.created_by

    return {
        "id": order.id,
        "status": order.status,
        "created_at": order.created_at,
        "updated_at": order.updated_at,
        "delivery_date": order.delivery_date,
        "delivery_time": order.delivery_time,
        "delivery_note": order.delivery_note,
        "client_name": order.client.name,
        "created_by": (
            creator.full_name or creator.tg_username or str(creator.tg_user_id)
        ),
        "items": [
            {
                "id": item.id,
                "product_name": item.product_name,
                "quantity": item.quantity,
                "unit": item.unit,
                "confidence": item.confidence,
            }
            for item in order.items
        ],
        "messages": [
            {
                "id": message.id,
                "text": message.text,
                "message_type": message.message_type,
                "created_at": message.created_at,
            }
            for message in order.messages
        ],
        "status_history": [
            {
                "old_status": history.old_status,
                "new_status": history.new_status,
                "changed_by_type": history.changed_by_type,
                "changed_by_user_id": history.changed_by_user_id,
                "comment": history.comment,
                "created_at": history.created_at,
            }
            for history in order.status_history
        ],
    }


def _change_order_status(
    session: Session,
    order: Order,
    new_status: str,
    changed_by_type: str,
    changed_by_user_id: int | None = None,
    comment: str | None = None,
    old_status_override: str | None = None,
) -> None:
    """Update order status and record the change in history."""

    old_status = (
        old_status_override if old_status_override is not None else order.status
    )

    order.status = new_status

    session.add(
        OrderStatusHistory(
            order_id=order.id,
            old_status=old_status,
            new_status=new_status,
            changed_by_type=changed_by_type,
            changed_by_user_id=changed_by_user_id,
            comment=comment,
        )
    )
