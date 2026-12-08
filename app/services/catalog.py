from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.product import Product
from app.models.unit import Unit


def get_active_catalog(session: Session) -> dict:
    products = session.scalars(select(Product).where(Product.is_active.is_(True))).all()

    units = session.scalars(select(Unit).where(Unit.is_active.is_(True))).all()

    return {
        "products": [
            {
                "id": product.id,
                "name": product.name,
            }
            for product in products
        ],
        "units": [
            {
                "id": unit.id,
                "name": unit.name,
                "short_name": unit.short_name,
            }
            for unit in units
        ],
    }
