
from typing import Literal

from fastapi import APIRouter, Depends, Query
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import EmailStr
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.enums import UserRoles
from app.models.user import User
from app.schemas.user import UserResponse, UserCreate
from app.core.security import get_current_user, required_role

from app.services.user_service import ( get_all_users_service,
                                        get_user_service,
                                        create_user_service,
                                        update_user_email_service,
                                        delete_user_service,
                                        user_login_service)


router = APIRouter(tags=["users"])


@router.get("/users", response_model=list[UserResponse])
def get_users(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    sort_by: Literal["id", "username", "email"] = "id",
    sort_order: Literal["asc", "desc"] = "asc",
    db: Session = Depends(get_db),
    current_user: User = Depends(
        required_role([UserRoles.ADMIN])
    ),
):
    return get_all_users_service(
        page, limit, sort_by, sort_order, db
    )


@router.get("/users/{user_id}", response_model=UserResponse)
def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_user_service(user_id, current_user, db)


@router.post("/users/create", response_model=UserResponse)
def create_user(
    user_data: UserCreate,
    db: Session = Depends(get_db),
):
    return create_user_service(user_data, db)


@router.put("/users/{user_id}", response_model=UserResponse)
def update_user_email(
    user_id: int,
    email: EmailStr,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return update_user_email_service(
        user_id, email, current_user, db
    )


@router.delete("/users/{user_id}")
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return delete_user_service(user_id, current_user, db)


@router.post("/user/login")
def user_login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    return user_login_service(
        form_data.username,
        form_data.password,
        db,
    )


@router.get("/user/me", response_model=UserResponse)
def get_me(
    current_user: User = Depends(get_current_user),
):
    return current_user
