
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.orders import Order, OrderItem
from app.models.product import Product
from app.models.carts import Cart, CartItem


def get_cart_for_update(db: Session, user_id: int):
    return db.scalar(
        select(Cart)
        .where(Cart.user_id == user_id)
        .with_for_update()
    )


def get_cart_items(db: Session, cart_id: int):
    return db.scalars(
        select(CartItem).where(CartItem.cart_id == cart_id)
    ).all()


def get_product_for_update(db: Session, product_id: int):
    return db.scalar(
        select(Product)
        .where(Product.id == product_id)
        .with_for_update()
    )


def create_order(db: Session, order: Order):
    db.add(order)


def create_order_item(db: Session, order_item: OrderItem):
    db.add(order_item)


def delete_cart_item(db: Session, cart_item: CartItem):
    db.delete(cart_item)


def get_order_with_items(db: Session, order_id: int):
    return db.scalar(
        select(Order)
        .where(Order.id == order_id)
        .options(
            selectinload(Order.items).selectinload(OrderItem.product)
        )
    )


def get_orders_by_user(db: Session, user_id: int):
    statement = (
        select(Order)
        .where(Order.user_id == user_id)
        .options(
            selectinload(Order.items).selectinload(OrderItem.product)
        )
        .order_by(Order.created_at.desc())
    )

    return db.scalars(statement).all()


def get_order_by_user(
    db: Session,
    order_id: int,
    user_id: int,
):
    return db.scalar(
        select(Order)
        .where(
            Order.id == order_id,
            Order.user_id == user_id,
        )
        .options(
            selectinload(Order.items).selectinload(OrderItem.product)
        )
    )


def get_order_for_update(
    db: Session,
    order_id: int,
    user_id: int,
):
    return db.scalar(
        select(Order)
        .where(
            Order.id == order_id,
            Order.user_id == user_id,
        )
        .with_for_update()
    )


def get_order_items(db: Session, order_id: int):
    return db.scalars(
        select(OrderItem).where(OrderItem.order_id == order_id)
    ).all()
