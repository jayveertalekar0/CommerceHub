
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.logging import logger
from app.models.orders import Order, OrderItem
from app.models.user import User

from app.repositories.order_repository import (
    get_cart_for_update,
    get_cart_items,
    get_product_for_update,
    create_order,
    create_order_item,
    delete_cart_item,
    get_order_with_items,
    get_orders_by_user,
    get_order_by_user,
    get_order_for_update,
    get_order_items,
)


def checkout_service(user: User, db: Session):
    try:
        cart = get_cart_for_update(db, user.id)

        if not cart:
            raise HTTPException(
                status_code=400,
                detail="cart not found",
            )

        cart_items = get_cart_items(db, cart.id)

        if not cart_items:
            raise HTTPException(
                status_code=400,
                detail="items not found",
            )

        total_amount = Decimal("0.00")

        order = Order(
            user_id=user.id,
            total_amount=total_amount,
            status="PENDING",
        )

        create_order(db, order)
        db.flush()

        for cart_item in cart_items:
            if cart_item.quantity <= 0:
                raise HTTPException(
                    status_code=400,
                    detail="Invalid product quantity",
                )

            product = get_product_for_update(
                db,
                cart_item.product_id,
            )

            if not product:
                raise HTTPException(
                    status_code=404,
                    detail=f"product {cart_item.product_id} not found",
                )

            if product.stock < cart_item.quantity:
                raise HTTPException(
                    status_code=400,
                    detail=f"insufficient stock for {product.name}",
                )

            product.stock -= cart_item.quantity

            order_item = OrderItem(
                order_id=order.id,
                product_id=product.id,
                product_name=product.name,
                price=product.price,
                quantity=cart_item.quantity,
            )

            create_order_item(db, order_item)

            total_amount += product.price * cart_item.quantity

        order.total_amount = total_amount

        for cart_item in cart_items:
            delete_cart_item(db, cart_item)

        db.commit()

        return get_order_with_items(db, order.id)

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        logger.exception("Unable to process checkout")
        raise HTTPException(
            status_code=500,
            detail="unable to process checkout",
        )


def get_orders_service(user: User, db: Session):
    return get_orders_by_user(db, user.id)


def get_order_by_id_service(
    order_id: int,
    user: User,
    db: Session,
):
    order = get_order_by_user(db, order_id, user.id)

    if not order:
        raise HTTPException(
            status_code=404,
            detail="order not found",
        )

    return order


def cancel_order_service(
    order_id: int,
    user: User,
    db: Session,
):
    try:
        order = get_order_for_update(
            db,
            order_id,
            user.id,
        )

        if not order:
            raise HTTPException(
                status_code=404,
                detail="order not found",
            )

        if order.status != "PENDING":
            raise HTTPException(
                status_code=403,
                detail="not allowed",
            )

        order_items = get_order_items(db, order.id)

        for item in order_items:
            product = get_product_for_update(
                db,
                item.product_id,
            )

            if not product:
                raise HTTPException(
                    status_code=404,
                    detail="product not found",
                )

            product.stock += item.quantity

        order.status = "CANCELLED"

        db.commit()

        return get_order_with_items(db, order_id)

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        logger.exception("Unable to cancel order")
        raise HTTPException(
            status_code=500,
            detail="unable to cancel order",
        )
