from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.db import get_db
from app.services.orders import (
    get_manager_order_details,
    get_manager_orders,
)

router = APIRouter()

templates = Jinja2Templates(directory="app/web/templates")


@router.get("/orders")
def orders_page(
    request: Request,
    db: Session = Depends(get_db),
):
    orders = get_manager_orders(db)

    return templates.TemplateResponse(
        request=request,
        name="orders.html",
        context={"orders": orders},
    )


@router.get("/orders/{order_id}")
def order_detail_page(
    request: Request,
    order_id: int,
    db: Session = Depends(get_db),
):
    order = get_manager_order_details(db, order_id)

    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")

    return templates.TemplateResponse(
        request=request,
        name="order_detail.html",
        context={"order": order},
    )
