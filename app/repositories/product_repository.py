from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.models.product import Product
from app.models.store import Store
from app.models.orders import Order, OrderItem
from app.models.carts import CartItem


def get_all_products_repo(db: Session,
                     filters : list,
                     sort_by : str,
                     sort_order : str,
                     offset: int,
                     limit: int):

    total = db.scalar(select(func.count(Product.id)).where(*filters))

    sort_column = {
        "id" : Product.id,
        "name" : Product.name,
        "price" : Product.price,
    }[sort_by]

    if sort_order == "desc":
        sort_column = sort_column.desc()
    else:
        sort_column = sort_column.asc()

    statement = select(Product).where(*filters)

    if sort_by == "id":
        statement = statement.order_by(sort_column)
    else:
        statement = statement.order_by(sort_column,Product.id.asc())

    statement = statement.offset(offset).limit(limit)

    products = db.scalars(statement).all()

    return total , products


def get_product_by_id_repo(db: Session,
                      product_id: int):
    product = db.get(Product, product_id)

    return product


def get_store_by_id_repo(db: Session,
                    store_id: int):

    return db.get(Store,store_id)


def get_products_by_store_repo(db: Session,
                          store_id: int,
                          offset: int,
                          limit: int):
    total = db.scalar(select(func.count(Product.id)).
            where(Product.store_id == store_id))

    statement = (select(Product).where(Product.store_id == store_id).
                order_by(Product.id.asc()).
                offset(offset).
                limit(limit))

    products = db.scalars(statement).all()

    return total, products


def get_product_for_update_by_owner_repo(db: Session,
                                    product_id: int,
                                    owner_id: int):
    product = db.scalar(select(Product).join(Store,Product.store_id == Store.id).
              where(Product.id == product_id, Store.owner_id == owner_id).
              with_for_update(of=Product))

    return product


def product_has_order_items_repo(db: Session,
                            product_id: int):
    return db.scalar(select(OrderItem.id).
           where(OrderItem.product_id == product_id).
           limit(1)) is not None


def product_has_cart_items_repo(db: Session,
                           product_id: int):
    return db.scalar(select(CartItem.id).
           where(CartItem.product_id == product_id).
           limit(1)) is not None
