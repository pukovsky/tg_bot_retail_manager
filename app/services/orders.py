from sqlalchemy import select
from sqlalchemy.orm import sessionmaker, selectinload

from app.models import Order, OrderMessage


def create_draft_order(
    session_factory: sessionmaker,
    telegram_user_id: int,
) -> tuple[int, bool]:
    with session_factory() as session:
        existing_order_id = session.scalar(
            select(Order.id).where(
                Order.telegram_user_id == telegram_user_id,
                Order.status == "draft",
            )
        )

        if existing_order_id is not None:
            return existing_order_id, False

        order = Order(
            telegram_user_id=telegram_user_id,
            status="draft",
        )

        session.add(order)
        session.commit()
        session.refresh(order)

        return order.id, True
def save_order_message(
    session_factory: sessionmaker,
    telegram_user_id: int,
    text: str,
    tg_message_id: int,
) -> int | None:
    with session_factory() as session:
        order = session.scalar(
            select(Order).where(
                Order.telegram_user_id == telegram_user_id,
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
) -> bool:
    with session_factory() as session:
        order = session.scalar(
            select(Order).where(
                Order.telegram_user_id == telegram_user_id,
                Order.status == "draft",
            )
        )

        if order is None:
            return False

        order.status = "pending_processing"
        session.commit()

        return True

def cancel_order(
    session_factory: sessionmaker,
    telegram_user_id: int,
) -> bool:
    with session_factory() as session:
        order = session.scalar(
            select(Order).where(
                Order.telegram_user_id == telegram_user_id,
                Order.status == "draft",
            )
        )

        if order is None:
            return False

        order.status = "cancelled"
        session.commit()

        return True

def get_draft_order(
    session_factory: sessionmaker,
    telegram_user_id: int,
) -> dict | None:
    with session_factory() as session:
        order = session.scalar(
            select(Order)
            .where(
                Order.telegram_user_id == telegram_user_id,
                Order.status == "draft",
            )
            .options(selectinload(Order.messages))
        )

        if order is None:
            return None

        return {
            "id": order.id,
            "messages": [
                message.text
                for message in order.messages
                if message.text
            ],
        }
