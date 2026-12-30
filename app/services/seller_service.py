
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.logging import logger
from app.models.user import User

from app.repositories.seller_repository import (
    get_seller_order_items,
    get_order_by_id,
    get_seller_items_by_order,
    get_seller_order_item_for_update,
)


allowed_transitions = {
    "PENDING": ["PROCESSING"],
    "PROCESSING": ["SHIPPED"],
    "SHIPPED": ["DELIVERED"],
    "DELIVERED": [],
    "CANCELLED": [],
}


def get_seller_order_items_service(
    page: int,
    limit: int,
    sort_by: str,
    sort_order: str,
    user: User,
    db: Session,
):
    total, items = get_seller_order_items(
        db=db,
        seller_id=user.id,
        sort_by=sort_by,
        sort_order=sort_order,
        offset=(page - 1) * limit,
        limit=limit,
    )

    total_pages = (total + limit - 1) // limit

    return {
        "total": total,
        "page": page,
        "limit": limit,
        "total_pages": total_pages,
        "items": items,
    }


def get_seller_order_details_service(
    order_id: int,
    current_user: User,
    db: Session,
):
    order = get_order_by_id(db, order_id)

    if order is None:
        raise HTTPException(
            status_code=404,
            detail="Order not found",
        )

    items = get_seller_items_by_order(
        db,
        order_id,
        current_user.id,
    )

    if not items:
        raise HTTPException(
            status_code=404,
            detail="Order not found for this seller",
        )

    product_total = sum(
        (item.price * item.quantity for item in items),
        Decimal("0.00"),
    )

    return {
        "order_id": order.id,
        "order_status": order.status,
        "order_created_at": order.created_at,
        "seller_product_total": product_total,
        "items": items,
    }


def update_seller_order_item_status_service(
    item_id: int,
    new_status: str,
    user: User,
    db: Session,
):
    try:
        item = get_seller_order_item_for_update(
            db,
            item_id,
            user.id,
        )

        if item is None:
            raise HTTPException(
                status_code=404,
                detail="Item not found",
            )

        if new_status not in allowed_transitions[item.status]:
            raise HTTPException(
                status_code=400,
                detail="Invalid status transition",
            )

        item.status = new_status

        db.commit()
        db.refresh(item)

        return item

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        logger.exception("Unable to update order item status")
        raise HTTPException(
            status_code=500,
            detail="unable to update order item status",
        )
