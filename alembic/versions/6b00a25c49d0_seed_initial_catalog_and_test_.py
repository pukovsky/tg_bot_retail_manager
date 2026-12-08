"""seed initial catalog and test organization

Revision ID: 6b00a25c49d0
Revises: 7d6a0e765821
Create Date: 2026-12-05 15:06:17.539309

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "6b00a25c49d0"
down_revision: Union[str, Sequence[str], None] = "7d6a0e765821"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    conn = op.get_bind()

    # -------------------------------------------------
    # 1. Products catalog
    # -------------------------------------------------

    products_table = sa.table(
        "products",
        sa.column("name", sa.String(200)),
        sa.column("is_active", sa.Boolean()),
    )

    products = [
        "Молоко",
        "Кефир",
        "Сметана",
        "Творог",
        "Сыр",
        "Масло сливочное",
        "Яйца",
        "Хлеб",
        "Батон",
        "Мука",
        "Сахар",
        "Соль",
        "Рис",
        "Гречка",
        "Макароны",
        "Овсянка",
        "Картофель",
        "Морковь",
        "Лук",
        "Капуста",
        "Огурцы",
        "Помидоры",
        "Перец",
        "Яблоки",
        "Бананы",
        "Апельсины",
        "Лимоны",
        "Курица",
        "Говядина",
        "Свинина",
        "Фарш",
        "Колбаса",
        "Сосиски",
        "Рыба",
        "Сельдь",
        "Вода",
        "Сок",
        "Чай",
        "Кофе",
        "Печенье",
        "Конфеты",
        "Шоколад",
        "Растительное масло",
        "Майонез",
        "Кетчуп",
        "Консервы",
        "Горох",
        "Фасоль",
        "Замороженные овощи",
        "Мороженое",
    ]

    existing_products = set(
        conn.execute(sa.text("SELECT name FROM products")).scalars().all()
    )

    new_products = [
        {"name": name, "is_active": True}
        for name in products
        if name not in existing_products
    ]

    if new_products:
        op.bulk_insert(products_table, new_products)

    # -------------------------------------------------
    # 2. Units catalog
    # -------------------------------------------------

    units_table = sa.table(
        "units",
        sa.column("name", sa.String(100)),
        sa.column("short_name", sa.String(32)),
        sa.column("is_active", sa.Boolean()),
    )

    units = [
        {"name": "Штука", "short_name": "шт."},
        {"name": "Килограмм", "short_name": "кг"},
        {"name": "Грамм", "short_name": "г"},
        {"name": "Тонна", "short_name": "т"},
        {"name": "Литр", "short_name": "л"},
        {"name": "Миллилитр", "short_name": "мл"},
        {"name": "Упаковка", "short_name": "уп."},
        {"name": "Пачка", "short_name": "пач."},
        {"name": "Коробка", "short_name": "кор."},
        {"name": "Ящик", "short_name": "ящ."},
        {"name": "Бутылка", "short_name": "бут."},
        {"name": "Банка", "short_name": "бан."},
        {"name": "Пакет", "short_name": "пак."},
        {"name": "Мешок", "short_name": "меш."},
        {"name": "Рулон", "short_name": "рул."},
        {"name": "Пара", "short_name": "пар."},
        {"name": "Комплект", "short_name": "компл."},
        {"name": "Дюжина", "short_name": "дюж."},
    ]

    existing_units = set(
        conn.execute(sa.text("SELECT short_name FROM units")).scalars().all()
    )

    new_units = [
        {**unit, "is_active": True}
        for unit in units
        if unit["short_name"] not in existing_units
    ]

    if new_units:
        op.bulk_insert(units_table, new_units)

    # -------------------------------------------------
    # 3. Test organization
    # -------------------------------------------------

    organization_name = "Test Organization"

    client_id = conn.execute(
        sa.text("""
            SELECT id
            FROM clients
            WHERE name = :name
            ORDER BY id
            LIMIT 1
        """),
        {"name": organization_name},
    ).scalar_one_or_none()

    if client_id is None:
        client_id = conn.execute(
            sa.text("""
                INSERT INTO clients (name)
                VALUES (:name)
                RETURNING id
            """),
            {"name": organization_name},
        ).scalar_one()

    # -------------------------------------------------
    # 4. Test Telegram user
    # -------------------------------------------------

    conn.execute(
        sa.text("""
            INSERT INTO users (
                tg_user_id,
                tg_username,
                full_name,
                role,
                is_active,
                client_id
            )
            VALUES (
                :tg_user_id,
                :tg_username,
                :full_name,
                :role,
                :is_active,
                :client_id
            )
            ON CONFLICT (tg_user_id)
            DO UPDATE SET
                tg_username = EXCLUDED.tg_username,
                full_name = EXCLUDED.full_name,
                role = EXCLUDED.role,
                is_active = EXCLUDED.is_active,
                client_id = EXCLUDED.client_id
        """),
        {
            "tg_user_id": 307026153,
            "tg_username": "@llitovko",
            "full_name": "Литовко Елизавета",
            "role": "client",
            "is_active": True,
            "client_id": client_id,
        },
    )


def downgrade() -> None:
    # Seed data is intentionally preserved on downgrade.
    # This avoids deleting records that may have been used
    # or modified after the migration.
    pass
