
from sqlalchemy import select, func
from sqlalchemy.orm import Session, joinedload

from app.models.orders import Order, OrderItem
from app.models.product import Product
from app.models.store import Store


def get_seller_order_items(
    db: Session,
    seller_id: int,
    sort_by: str,
    sort_order: str,
    offset: int,
    limit: int,
):
    total = db.scalar(
        select(func.count(OrderItem.id))
        .join(Product, OrderItem.product_id == Product.id)
        .join(Store, Product.store_id == Store.id)
        .where(Store.owner_id == seller_id)
    )

    sort_column = {
        "id": OrderItem.id,
        "price": OrderItem.price,
        "quantity": OrderItem.quantity,
    }[sort_by]

    sort_column = (
        sort_column.asc()
        if sort_order == "asc"
        else sort_column.desc()
    )

    statement = (
        select(OrderItem)
        .join(Product, OrderItem.product_id == Product.id)
        .join(Store, Product.store_id == Store.id)
        .where(Store.owner_id == seller_id)
        .options(joinedload(OrderItem.product))
        .order_by(sort_column)
    )

    if sort_by != "id":
        statement = statement.order_by(sort_column, OrderItem.id.asc())

    statement = statement.offset(offset).limit(limit)

    items = db.scalars(statement).all()

    return total, items


def get_order_by_id(db: Session, order_id: int):
    return db.get(Order, order_id)


def get_seller_items_by_order(
    db: Session,
    order_id: int,
    seller_id: int,
):
    statement = (
        select(OrderItem)
        .join(Product, OrderItem.product_id == Product.id)
        .join(Store, Product.store_id == Store.id)
        .where(
            OrderItem.order_id == order_id,
            Store.owner_id == seller_id,
        )
        .options(joinedload(OrderItem.product))
    )

    return db.scalars(statement).all()


def get_seller_order_item_for_update(
    db: Session,
    item_id: int,
    seller_id: int,
):
    return db.scalar(
        select(OrderItem)
        .join(Product, OrderItem.product_id == Product.id)
        .join(Store, Product.store_id == Store.id)
        .where(
            OrderItem.id == item_id,
            Store.owner_id == seller_id,
        )
        .options(joinedload(OrderItem.product))
        .with_for_update(of=OrderItem)
    )
