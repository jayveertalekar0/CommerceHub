
from fastapi import HTTPException
from pydantic import EmailStr
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.logging import logger
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
)
from app.models.enums import UserRoles
from app.models.user import User
from app.schemas.user import UserCreate

from app.repositories.user_repository import (
    get_all_users,
    get_user_by_id,
    get_user_for_update,
    get_user_by_email,
    get_existing_email,
    create_user,
    user_has_store,
    user_has_order,
    user_has_cart,
    delete_user,
)


def get_all_users_service(
    page: int,
    limit: int,
    sort_by: str,
    sort_order: str,
    db: Session,
):
    return get_all_users(
        db,
        sort_by,
        sort_order,
        (page - 1) * limit,
        limit,
    )


def get_user_service(
    user_id: int,
    current_user: User,
    db: Session,
):
    user = get_user_by_id(db, user_id)

    if not user:
        raise HTTPException(status_code=404,detail="User not found",)

    if user.id != current_user.id and current_user.role != UserRoles.ADMIN:
        raise HTTPException(status_code=403,detail="You are not authorized to perform this action",)

    return user


def create_user_service(
    user_data: UserCreate,
    db: Session,
):
    try:
        existing_user = get_user_by_email(db, user_data.email)

        if existing_user:
            raise HTTPException(status_code=400,detail="Email already registered",)

        new_user = User(
            email=user_data.email,
            username=user_data.username,
            password_hash=hash_password(user_data.password),
            role=UserRoles.CUSTOMER,
        )

        create_user(db, new_user)

        db.commit()
        db.refresh(new_user)

        return new_user

    except HTTPException:
        db.rollback()
        raise

    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409,detail="Email already registered",)

    except Exception:
        db.rollback()
        logger.exception("Unable to create user")
        raise HTTPException(status_code=500,detail="unable to create user",)


def update_user_email_service(
    user_id: int,
    email: EmailStr,
    current_user: User,
    db: Session,
):
    try:
        user = get_user_by_id(db, user_id)

        if not user:
            raise HTTPException(status_code=404,detail="User not found",)

        if user.id != current_user.id:
            raise HTTPException(status_code=403,detail="You are not authorized to perform this action",)

        if user.email == email:
            return user

        existing_email = get_existing_email(
            db,
            email,
            current_user.id,
        )

        if existing_email:
            raise HTTPException(status_code=409,detail="Email already registered",)

        user.email = email

        db.commit()
        db.refresh(user)

        return user

    except HTTPException:
        db.rollback()
        raise

    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409,detail="Email already registered",)

    except Exception:
        db.rollback()
        logger.exception("Unable to update user")
        raise HTTPException(status_code=500,detail="unable to update user",)


def delete_user_service(
    user_id: int,
    current_user: User,
    db: Session,
):
    try:
        user = get_user_for_update(db, user_id)

        if not user:
            raise HTTPException(
                status_code=404,
                detail="User not found",
            )

        if user.id != current_user.id:
            raise HTTPException(status_code=403,detail="You are not authorized to perform this action",)

        if (
            user_has_store(db, user_id)
            or user_has_order(db, user_id)
            or user_has_cart(db, user_id)
        ):
            raise HTTPException(status_code=409,
                                detail="cannot delete user with existing stores,orders or cart",)

        delete_user(db, user)
        db.commit()

        return {"status": "user deleted"}

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        logger.exception("Unable to delete user")
        raise HTTPException(status_code=500,detail="unable to delete user",)


def user_login_service(
    email: str,
    password: str,
    db: Session,
):
    user = get_user_by_email(db, email)

    if not user or not verify_password(password, user.password_hash):
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = create_access_token(
        data={"sub": str(user.id)}
    )

    return {
        "access_token": token,
        "token_type": "bearer",
    }
