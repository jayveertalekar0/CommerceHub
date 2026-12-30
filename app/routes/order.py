
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.models.user import User
from app.schemas.order import OrderResponse
from app.core.security import get_current_user
from app.db.database import get_db

from app.services.order_service import (
    checkout_service,
    get_orders_service,
    get_order_by_id_service,
    cancel_order_service,
)


router = APIRouter(tags=["order"])


@router.post("/orders/checkout", response_model=OrderResponse)
def checkout(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return checkout_service(user, db)


@router.get("/orders", response_model=list[OrderResponse])
def get_orders(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return get_orders_service(current_user, db)


@router.get("/orders/{order_id}", response_model=OrderResponse)
def get_order_by_id(
    order_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return get_order_by_id_service(order_id, user, db)


@router.put("/orders/{order_id}/cancel", response_model=OrderResponse)
def cancel_order(
    order_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return cancel_order_service(order_id, user, db)
