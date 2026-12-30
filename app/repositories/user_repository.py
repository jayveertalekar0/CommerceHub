
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.store import Store
from app.models.orders import Order
from app.models.carts import Cart


def get_all_users(
    db: Session,
    sort_by: str,
    sort_order: str,
    offset: int,
    limit: int,
):
    sort_columns = {
        "id": User.id,
        "username": User.username,
        "email": User.email,
    }

    sort_column = sort_columns[sort_by]

    sort_column = (
        sort_column.asc()
        if sort_order == "asc"
        else sort_column.desc()
    )

    statement = select(User).order_by(sort_column)

    if sort_by != "id":
        statement = statement.order_by(sort_column, User.id.asc())

    statement = statement.offset(offset).limit(limit)

    return db.scalars(statement).all()


def get_user_by_id(db: Session, user_id: int):
    return db.scalar(
        select(User).where(User.id == user_id)
    )


def get_user_for_update(db: Session, user_id: int):
    return db.scalar(
        select(User)
        .where(User.id == user_id)
        .with_for_update()
    )


def get_user_by_email(db: Session, email: str):
    return db.scalar(
        select(User).where(User.email == email)
    )


def get_existing_email(
    db: Session,
    email: str,
    user_id: int,
):
    return db.scalar(
        select(User.id).where(
            User.email == email,
            User.id != user_id,
        )
    )


def create_user(db: Session, user: User):
    db.add(user)
    return user


def user_has_store(db: Session, user_id: int):
    return db.scalar(
        select(Store.id)
        .where(Store.owner_id == user_id)
        .limit(1)
    ) is not None


def user_has_order(db: Session, user_id: int):
    return db.scalar(
        select(Order.id)
        .where(Order.user_id == user_id)
        .limit(1)
    ) is not None


def user_has_cart(db: Session, user_id: int):
    return db.scalar(
        select(Cart.id)
        .where(Cart.user_id == user_id)
        .limit(1)
    ) is not None


def delete_user(db: Session, user: User):
    db.delete(user)
