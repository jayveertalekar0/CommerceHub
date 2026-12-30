from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.store import Store
from app.models.product import Product


def create_store_repo(db: Session,store : Store):
    db.add(store)
    return store


def get_all_stores_repo(db: Session,sort_by : str,
                        sort_order : str,
                        offset : int,
                        limit : int):

    sort_column = {
        "id" : Store.id,
        "name" : Store.name,
    }[sort_by]

    sort_column = (sort_column.asc() if sort_order == "asc" else sort_column.desc())

    statement = select(Store).order_by(sort_column)

    if sort_by == "name":
        statement = statement.order_by(sort_column,Store.id.asc())

    statement = statement.offset(offset).limit(limit)

    return db.scalars(statement).all()


def get_stores_by_owner_repo(db: Session,owner_id : int,
                             sort_by : str,
                             sort_order : str,
                             offset : int,
                             limit : int):

    sort_column = {
        "id" : Store.id,
        "name" : Store.name,
    }[sort_by]

    sort_column = (sort_column.asc() if sort_order == "asc" else sort_column.desc())

    statement = select(Store).where(Store.owner_id == owner_id).order_by(sort_column)

    if sort_by == "name":
        statement = statement.order_by(sort_column,Store.id.asc())

    statement = statement.offset(offset).limit(limit)

    return db.scalars(statement).all()


def get_store_by_id_repo(db: Session,store_id : int):

    store = db.get(Store,store_id)

    return store


def get_store_for_update_repo(db: Session,store_id : int):

    return db.scalar(select(Store).
                     where(Store.id == store_id).
                     with_for_update())

def product_exists_in_store_repo(db: Session,store_id : int):

    return db.scalar(select(Product.id).
                     where(Product.store_id == store_id).
                     limit(1)
                     ) is not None











